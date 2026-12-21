"""Regression tests for supported README filename variants."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.scanner import scan_project


class ReadmeVariantTests(unittest.TestCase):
    def test_common_readme_variants_are_recognized(self) -> None:
        for filename in ("README.rst", "README"):
            with self.subTest(filename=filename), TemporaryDirectory() as directory:
                root = Path(directory)
                (root / filename).write_text("Project documentation\n")
                codes = {item.code for item in scan_project(root)}
                self.assertNotIn("DOCS001", codes)
                self.assertNotIn("DOCS002", codes)

    def test_warns_when_readme_is_empty(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("")
            codes = {item.code for item in scan_project(root)}

        self.assertIn("DOCS002", codes)
        self.assertNotIn("DOCS001", codes)

    def test_warns_when_readme_contains_only_whitespace(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(" \n\t")
            codes = {item.code for item in scan_project(root)}

        self.assertIn("DOCS002", codes)


if __name__ == "__main__":
    unittest.main()
