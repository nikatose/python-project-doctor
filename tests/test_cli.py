"""Tests for the command-line interface."""

import json
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest

from project_doctor.cli import main


class CliTests(unittest.TestCase):
    def run_cli(self, args: list[str]) -> tuple[int, str]:
        output = StringIO()
        with redirect_stdout(output):
            code = main(args)
        return code, output.getvalue()

    def test_json_output_is_valid(self) -> None:
        with TemporaryDirectory() as directory:
            code, output = self.run_cli([directory, "--format", "json"])

        self.assertEqual(code, 0)
        payload = json.loads(output)
        self.assertIsInstance(payload, list)
        self.assertIn("code", payload[0])

    def test_json_output_is_empty_for_clean_project(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text(
                '[project]\nname = "sample"\nversion = "1.0.0"\n'
            )
            (root / "README.md").write_text("# Sample\n")
            (root / ".gitignore").write_text("__pycache__/\n")
            tests_dir = root / "tests"
            tests_dir.mkdir()
            (tests_dir / "test_sample.py").write_text("def test_example(): pass\n")
            (root / ".venv").mkdir()

            code, output = self.run_cli([directory, "--format", "json"])

        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output), [])

    def test_version_flag_prints_version_and_exits_successfully(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            with self.assertRaises(SystemExit) as exit_info:
                main(["--version"])

        self.assertEqual(exit_info.exception.code, 0)
        self.assertIn("project-doctor", output.getvalue())

    def test_strict_mode_fails_on_warnings(self) -> None:
        with TemporaryDirectory() as directory:
            code, _ = self.run_cli([directory, "--strict"])

        self.assertEqual(code, 1)

    def test_nonexistent_path_returns_error_code(self) -> None:
        with TemporaryDirectory() as directory:
            missing = str(Path(directory) / "missing")
            error_output = StringIO()
            with redirect_stderr(error_output):
                code = main([missing])

        self.assertEqual(code, 2)
        self.assertIn("does not exist", error_output.getvalue())


if __name__ == "__main__":
    unittest.main()
