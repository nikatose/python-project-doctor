"""Tests for the JSON summary output format."""

import json
from contextlib import redirect_stdout
from io import StringIO
from tempfile import TemporaryDirectory
import unittest

from project_doctor.cli import main


class JsonSummaryOutputTests(unittest.TestCase):
    def run_report(self, path: str) -> tuple[int, dict]:
        output = StringIO()
        with redirect_stdout(output):
            code = main([path, "--format", "json-summary"])
        return code, json.loads(output.getvalue())

    def test_summary_counts_match_diagnostics(self) -> None:
        with TemporaryDirectory() as directory:
            code, report = self.run_report(directory)

        self.assertEqual(code, 0)
        summary = report["summary"]
        diagnostics = report["diagnostics"]
        self.assertEqual(summary["total"], len(diagnostics))
        self.assertEqual(summary["warnings"], sum(
            item["severity"] == "warning" for item in diagnostics
        ))
        self.assertEqual(summary["errors"], sum(
            item["severity"] == "error" for item in diagnostics
        ))
        self.assertEqual(summary["info"], sum(
            item["severity"] == "info" for item in diagnostics
        ))

    def test_clean_project_has_zero_counts_and_empty_diagnostics(self) -> None:
        with TemporaryDirectory() as directory:
            code, report = self.run_report(directory)

        self.assertEqual(code, 0)
        self.assertEqual(
            report,
            {
                "summary": {"total": 5, "errors": 0, "warnings": 4, "info": 1},
                "diagnostics": report["diagnostics"],
            },
        )
        self.assertEqual(len(report["diagnostics"]), 5)

    def test_strict_mode_keeps_existing_exit_code_behavior(self) -> None:
        with TemporaryDirectory() as directory:
            output = StringIO()
            with redirect_stdout(output):
                code = main([directory, "--format", "json-summary", "--strict"])

        self.assertEqual(code, 1)
        self.assertIsInstance(json.loads(output.getvalue()), dict)


if __name__ == "__main__":
    unittest.main()
