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
        choices=("text", "json"),
        default="text",
        help="Output format (default: text).",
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


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        findings = scan_project(Path(args.path))
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps([asdict(item) for item in findings], indent=2))
    else:
        print(render_text(findings))
        print(f"\nSummary: {len(findings)} finding(s).")

    has_problems = any(item.severity in {"warning", "error"} for item in findings)
    return 1 if args.strict and has_problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
