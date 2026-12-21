"""Tests for SARIF report output."""

import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.cli import main


class SarifOutputTests(unittest.TestCase):
    def run_report(self, path: str, *args: str) -> tuple[int, dict]:
        output = StringIO()
        with redirect_stdout(output):
            code = main([path, "--format", "sarif", *args])
        return code, json.loads(output.getvalue())

    def test_report_uses_sarif_2_1_0_structure(self) -> None:
        with TemporaryDirectory() as directory:
            code, report = self.run_report(directory)

        self.assertEqual(code, 0)
        self.assertEqual(report["version"], "2.1.0")
        self.assertEqual(len(report["runs"]), 1)
        run = report["runs"][0]
        self.assertEqual(run["tool"]["driver"]["name"], "Python Project Doctor")
        self.assertTrue(run["results"])
        self.assertTrue(run["tool"]["driver"]["rules"])

    def test_diagnostic_severities_map_to_sarif_levels(self) -> None:
        with TemporaryDirectory() as directory:
            code, report = self.run_report(directory)

        self.assertEqual(code, 0)
        levels = {result["level"] for result in report["runs"][0]["results"]}
        self.assertEqual(levels, {"warning", "note"})

    def test_clean_project_has_no_sarif_results(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text(
                '[project]\nname = "sample"\nversion = "1.0.0"\n'
            )
            (root / "README.md").write_text("# Sample\n")
            (root / ".gitignore").write_text("__pycache__/\n")
            tests = root / "tests"
            tests.mkdir()
            (tests / "test_sample.py").write_text("def test_sample(): pass\n")
            (root / ".venv").mkdir()

            code, report = self.run_report(directory, "--strict")

        self.assertEqual(code, 0)
        self.assertEqual(report["runs"][0]["results"], [])

    def test_error_diagnostics_use_error_level(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text("[project\n")
            code, report = self.run_report(directory)

        self.assertEqual(code, 0)
        results = report["runs"][0]["results"]
        self.assertTrue(any(item["level"] == "error" for item in results))

    def test_sarif_output_keeps_strict_exit_code_behavior(self) -> None:
        with TemporaryDirectory() as directory:
            code, report = self.run_report(directory, "--strict")

        self.assertEqual(code, 1)
        self.assertIn("results", report["runs"][0])


if __name__ == "__main__":
    unittest.main()
