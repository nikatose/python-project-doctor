"""Tests for project diagnostics."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.scanner import scan_project


class ScanProjectTests(unittest.TestCase):
    def test_empty_project_reports_missing_basics(self) -> None:
        with TemporaryDirectory() as directory:
            codes = {item.code for item in scan_project(Path(directory))}

        self.assertIn("DEPENDENCIES001", codes)
        self.assertIn("DOCS001", codes)
        self.assertIn("GIT001", codes)
        self.assertIn("TESTS001", codes)
        self.assertIn("ENVIRONMENT001", codes)

    def test_well_documented_project_has_no_warnings(self) -> None:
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

            findings = scan_project(root)

        self.assertFalse(
            [item for item in findings if item.severity in {"warning", "error"}]
        )
        self.assertEqual([item.code for item in findings], ["ENVIRONMENT001"])

    def test_missing_path_raises_value_error(self) -> None:
        with TemporaryDirectory() as directory:
            missing = Path(directory) / "missing"
            with self.assertRaises(ValueError):
                scan_project(missing)

    def test_file_path_raises_value_error(self) -> None:
        with TemporaryDirectory() as directory:
            file_path = Path(directory) / "not-a-directory"
            file_path.write_text("data")
            with self.assertRaises(ValueError):
                scan_project(file_path)


if __name__ == "__main__":
    unittest.main()
