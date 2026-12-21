"""Command-line interface for Python Project Doctor."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from project_doctor import __version__
from project_doctor.scanner import scan_project


SEVERITY_RANKS = {"info": 1, "warning": 2, "error": 3}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="project-doctor",
        description="Inspect a Python project for common setup issues.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Project directory to inspect (default: current directory).",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json", "json-summary", "markdown", "sarif"),
        default="text",
        help="Output format: text, json, json-summary, markdown, or sarif (default: text).",
    )
    parser.add_argument(
        "--output",
        metavar="FILE",
        help="Write the report to FILE instead of standard output.",
    )
    failure_group = parser.add_mutually_exclusive_group()
    failure_group.add_argument(
        "--strict",
        action="store_true",
        help="Return exit code 1 when warnings or errors are found.",
    )
    failure_group.add_argument(
        "--fail-on",
        choices=("info", "warning", "error"),
        metavar="SEVERITY",
        help=(
            "Return exit code 1 when a finding at this severity or higher is present "
            "(info, warning, or error)."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def render_text(findings: list) -> str:
    if not findings:
        return "No issues found. Your project passed the initial checks."

    lines = []
    for finding in findings:
        lines.append(f"[{finding.severity.upper()}] {finding.code}: {finding.message}")
        lines.append(f"  Recommendation: {finding.recommendation}")
    return "\n".join(lines)


def render_json_summary(findings: list) -> str:
    """Render diagnostics together with severity totals."""
    summary = {
        "total": len(findings),
        "errors": sum(item.severity == "error" for item in findings),
        "warnings": sum(item.severity == "warning" for item in findings),
        "info": sum(item.severity == "info" for item in findings),
    }
    return json.dumps(
        {"summary": summary, "diagnostics": [asdict(item) for item in findings]},
        indent=2,
    )


def render_markdown(findings: list) -> str:
    """Render findings as a Markdown report."""
    if not findings:
        return "# Python Project Doctor\n\nNo issues found."

    lines = ["# Python Project Doctor", "", f"Found {len(findings)} issue(s).", ""]
    for finding in findings:
        lines.extend([
            f"## {finding.code} - {finding.severity.upper()}",
            "",
            finding.message,
            "",
            f"**Recommendation:** {finding.recommendation}",
            "",
        ])
    return "\n".join(lines).rstrip()


def render_sarif(findings: list) -> str:
    """Render findings as a SARIF 2.1.0 document for code-scanning tools."""
    levels = {"error": "error", "warning": "warning", "info": "note"}
    rules_by_code = {}
    for finding in findings:
        rules_by_code.setdefault(finding.code, finding)

    rules = [
        {
            "id": code,
            "name": code,
            "shortDescription": {"text": finding.message},
            "fullDescription": {"text": finding.recommendation},
            "defaultConfiguration": {"level": levels[finding.severity]},
        }
        for code, finding in sorted(rules_by_code.items())
    ]
    results = [
        {
            "ruleId": finding.code,
            "level": levels[finding.severity],
            "message": {"text": finding.message},
            "properties": {"recommendation": finding.recommendation},
        }
        for finding in findings
    ]
    report = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "Python Project Doctor",
                        "version": __version__,
                        "rules": rules,
                    }
                },
                "results": results,
            }
        ],
    }
    return json.dumps(report, indent=2)


def render_report(output_format: str, findings: list) -> str:
    """Render findings in the requested format without performing file I/O."""
    if output_format == "json":
        return json.dumps([asdict(item) for item in findings], indent=2)
    if output_format == "json-summary":
        return render_json_summary(findings)
    if output_format == "markdown":
        return render_markdown(findings)
    if output_format == "sarif":
        return render_sarif(findings)

    report = render_text(findings)
    return f"{report}\n\nSummary: {len(findings)} finding(s)."


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        findings = scan_project(Path(args.path))
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    report = render_report(args.format, findings)
    if args.output:
        try:
            Path(args.output).expanduser().write_text(report + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"Error: cannot write report to {args.output}: {exc}", file=sys.stderr)
            return 2
    else:
        print(report)

    threshold = "warning" if args.strict else args.fail_on
    if threshold is None:
        return 0

    minimum_rank = SEVERITY_RANKS[threshold]
    has_matching_finding = any(
        SEVERITY_RANKS[item.severity] >= minimum_rank for item in findings
    )
    return 1 if has_matching_finding else 0


if __name__ == "__main__":
    raise SystemExit(main())
