"""Tests for configurable CLI failure severity."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.cli import main


class FailOnSeverityTests(unittest.TestCase):
    def run_cli(self, path: str, *args: str) -> int:
        output = StringIO()
        with redirect_stdout(output):
            return main([path, *args])

    def test_info_threshold_fails_on_informational_findings(self) -> None:
        with TemporaryDirectory() as directory:
            code = self.run_cli(directory, "--fail-on", "info")
        self.assertEqual(code, 1)

    def test_warning_threshold_fails_on_warnings(self) -> None:
        with TemporaryDirectory() as directory:
            code = self.run_cli(directory, "--fail-on", "warning")
        self.assertEqual(code, 1)

    def test_error_threshold_ignores_warnings_and_info(self) -> None:
        with TemporaryDirectory() as directory:
            code = self.run_cli(directory, "--fail-on", "error")
        self.assertEqual(code, 0)

    def test_error_threshold_fails_on_error_diagnostics(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text("[project\n")
            code = self.run_cli(directory, "--fail-on", "error")
        self.assertEqual(code, 1)

    def test_strict_remains_an_alias_for_warning_threshold(self) -> None:
        with TemporaryDirectory() as directory:
            strict_code = self.run_cli(directory, "--strict")
            warning_code = self.run_cli(directory, "--fail-on", "warning")
        self.assertEqual(strict_code, warning_code)

    def test_strict_and_fail_on_cannot_be_combined(self) -> None:
        with TemporaryDirectory() as directory:
            with self.assertRaises(SystemExit) as error:
                main([directory, "--strict", "--fail-on", "error"])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
