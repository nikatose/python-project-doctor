"""Tests for CLI exit codes with and without strict mode."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.cli import main


class StrictModeExitCodeTests(unittest.TestCase):
    def test_strict_mode_returns_one_when_warnings_exist(self) -> None:
        with TemporaryDirectory() as directory:
            code = main([directory, "--strict"])

        self.assertEqual(code, 1)

    def test_strict_mode_returns_zero_for_info_only_findings(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text(
                '[project]\nname = "sample"\nversion = "1.0.0"\n'
            )
            (root / "README.md").write_text("# Sample\n")
            (root / ".gitignore").write_text("__pycache__/\n")
            tests_dir = root / "tests"
            tests_dir.mkdir()
            (tests_dir / "test_sample.py").write_text("def test_sample(): pass\n")

            code = main([directory, "--strict"])

        self.assertEqual(code, 0)

    def test_non_strict_mode_returns_zero_when_warnings_exist(self) -> None:
        with TemporaryDirectory() as directory:
            code = main([directory])

        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
