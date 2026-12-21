"""Tests for writing CLI reports to a file."""

import json
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.cli import main


class ReportFileOutputTests(unittest.TestCase):
    def test_writes_json_report_without_printing_to_stdout(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            output_path = root / "report.json"
            stdout = StringIO()
            with redirect_stdout(stdout):
                code = main([directory, "--format", "json", "--output", str(output_path)])

            report = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(code, 0)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIsInstance(report, list)

    def test_writes_sarif_report_to_file(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            output_path = root / "report.sarif"
            code = main([directory, "--format", "sarif", "--output", str(output_path)])
            report = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(code, 0)
        self.assertEqual(report["version"], "2.1.0")

    def test_write_failure_returns_two_and_reports_error(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            missing_parent = root / "missing" / "report.txt"
            stderr = StringIO()
            with redirect_stderr(stderr):
                code = main([directory, "--output", str(missing_parent)])

        self.assertEqual(code, 2)
        self.assertIn("cannot write report", stderr.getvalue())

    def test_file_output_preserves_strict_exit_status(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            output_path = root / "report.md"
            code = main(
                [directory, "--strict", "--format", "markdown", "--output", str(output_path)]
            )
            output_exists = output_path.is_file()

        self.assertEqual(code, 1)
        self.assertTrue(output_exists)


if __name__ == "__main__":
    unittest.main()
