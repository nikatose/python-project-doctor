"""Tests for pyproject.toml syntax validation."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.scanner import scan_project


class PyprojectValidationTests(unittest.TestCase):
    def test_reports_invalid_toml(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text("[project\nname = 'sample'\n")

            findings = scan_project(root)

        diagnostic = next(item for item in findings if item.code == "PYPROJECT001")
        self.assertEqual(diagnostic.severity, "error")
        self.assertIn("valid TOML", diagnostic.message)
        self.assertTrue(diagnostic.recommendation)

    def test_accepts_valid_toml(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text("[project]\nname = 'sample'\n")

            codes = {item.code for item in scan_project(root)}

        self.assertNotIn("PYPROJECT001", codes)

    def test_does_not_require_pyproject_for_legacy_projects(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "setup.py").write_text("from setuptools import setup\nsetup()\n")

            codes = {item.code for item in scan_project(root)}

        self.assertNotIn("PYPROJECT001", codes)


if __name__ == "__main__":
    unittest.main()
