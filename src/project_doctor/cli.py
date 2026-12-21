"""Command-line interface for Python Project Doctor."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from project_doctor import __version__
from project_doctor.scanner import scan_project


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
        choices=("text", "json", "json-summary", "markdown"),
        default="text",
        help="Output format: text, json, json-summary, or markdown (default: text).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return exit code 1 when warnings or errors are found.",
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


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        findings = scan_project(Path(args.path))
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps([asdict(item) for item in findings], indent=2))
    elif args.format == "json-summary":
        print(render_json_summary(findings))
    elif args.format == "markdown":
        print(render_markdown(findings))
    else:
        print(render_text(findings))
        print(f"\nSummary: {len(findings)} finding(s).")

    has_problems = any(item.severity in {"warning", "error"} for item in findings)
    return 1 if args.strict and has_problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
