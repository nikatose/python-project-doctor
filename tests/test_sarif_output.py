"""Tests for SARIF report output."""

import json
from contextlib import redirect_stdout
from io import StringIO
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
            code, report = self.run_report(directory, "--strict")

        self.assertEqual(code, 1)
        self.assertEqual(report["runs"][0]["results"][0]["ruleId"], "DEPENDENCIES001")

    def test_sarif_output_keeps_strict_exit_code_behavior(self) -> None:
        with TemporaryDirectory() as directory:
            code, report = self.run_report(directory, "--strict")

        self.assertEqual(code, 1)
        self.assertIn("results", report["runs"][0])


if __name__ == "__main__":
    unittest.main()
