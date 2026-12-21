"""Tests for pyproject.toml syntax and PEP 621 metadata validation."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.scanner import scan_project


class PyprojectValidationTests(unittest.TestCase):
    def scan_config(self, content: str) -> set[str]:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text(content, encoding="utf-8")
            return {item.code for item in scan_project(root)}

    def test_reports_invalid_toml(self) -> None:
        codes = self.scan_config("[project\nname = 'sample'\n")
        self.assertIn("PYPROJECT001", codes)

    def test_accepts_valid_pep621_metadata(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\nversion = "1.2.3"\n'
        )
        self.assertNotIn("PYPROJECT001", codes)
        self.assertNotIn("PYPROJECT002", codes)
        self.assertNotIn("PYPROJECT003", codes)

    def test_reports_missing_project_name(self) -> None:
        codes = self.scan_config('[project]\nversion = "1.0"\n')
        self.assertIn("PYPROJECT002", codes)

    def test_accepts_omitted_optional_version(self) -> None:
        codes = self.scan_config('[project]\nname = "sample"\n')
        self.assertNotIn("PYPROJECT003", codes)

    def test_accepts_dynamically_provided_version(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\ndynamic = ["version"]\n'
        )
        self.assertNotIn("PYPROJECT003", codes)

    def test_rejects_dynamic_field_that_is_not_an_array(self) -> None:
        codes = self.scan_config(
            '[project]\\nname = "sample"\\ndynamic = "version"\\n'
        )
        self.assertIn("PYPROJECT006", codes)
        self.assertNotIn("PYPROJECT003", codes)

    def test_rejects_non_string_dynamic_entries(self) -> None:
        codes = self.scan_config(
            '[project]\\nname = "sample"\\ndynamic = [1]\\n'
        )
        self.assertIn("PYPROJECT006", codes)
        self.assertNotIn("PYPROJECT003", codes)

    def test_rejects_version_declared_as_static_and_dynamic(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\nversion = "1.0"\n'
            'dynamic = ["version"]\n'
        )
        self.assertIn("PYPROJECT003", codes)

    def test_accepts_valid_required_and_optional_dependencies(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\n'
            'dependencies = ["requests>=2"]\n'
            '[project.optional-dependencies]\ntest = ["pytest>=8"]\n'
        )
        self.assertNotIn("PYPROJECT004", codes)

    def test_rejects_non_string_dependency_entries(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\ndependencies = [1]\n'
        )
        self.assertIn("PYPROJECT004", codes)

    def test_rejects_invalid_optional_dependency_group(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\n'
            '[project.optional-dependencies]\ntest = "pytest"\n'
        )
        self.assertIn("PYPROJECT004", codes)

    def test_rejects_static_and_dynamic_dependency_declarations(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\ndependencies = ["requests"]\n'
            'dynamic = ["dependencies"]\n'
        )
        self.assertIn("PYPROJECT004", codes)

    def test_accepts_requires_python_string(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\nrequires-python = ">=3.10"\n'
        )
        self.assertNotIn("PYPROJECT005", codes)

    def test_accepts_omitted_requires_python(self) -> None:
        codes = self.scan_config('[project]\nname = "sample"\n')
        self.assertNotIn("PYPROJECT005", codes)

    def test_rejects_empty_requires_python(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\nrequires-python = "  "'
        )
        self.assertIn("PYPROJECT005", codes)

    def test_rejects_non_string_requires_python(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\nrequires-python = 3.10'
        )
        self.assertIn("PYPROJECT005", codes)

    def test_rejects_static_and_dynamic_requires_python(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\nrequires-python = ">=3.10"\n'
            'dynamic = ["requires-python"]\n'
        )
        self.assertIn("PYPROJECT005", codes)

    def test_accepts_dynamic_requires_python(self) -> None:
        codes = self.scan_config(
            '[project]\nname = "sample"\ndynamic = ["requires-python"]\n'
        )
        self.assertNotIn("PYPROJECT005", codes)

    def test_tool_only_pyproject_remains_valid(self) -> None:
        codes = self.scan_config("[tool.example]\nsetting = true\n")
        self.assertNotIn("PYPROJECT002", codes)
        self.assertNotIn("PYPROJECT003", codes)

    def test_does_not_require_pyproject_for_legacy_projects(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "setup.py").write_text("from setuptools import setup\nsetup()\n")
            codes = {item.code for item in scan_project(root)}
        self.assertNotIn("PYPROJECT001", codes)
        self.assertNotIn("PYPROJECT002", codes)
        self.assertNotIn("PYPROJECT003", codes)


if __name__ == "__main__":
    unittest.main()
