"""Tests for .gitignore diagnostics."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.scanner import scan_project


class GitignoreCheckTests(unittest.TestCase):
    def test_warns_when_gitignore_is_empty(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".gitignore").write_text("")
            codes = {item.code for item in scan_project(root)}

        self.assertIn("GIT002", codes)
        self.assertNotIn("GIT001", codes)

    def test_warns_when_gitignore_contains_only_whitespace(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".gitignore").write_text("  \n\t")
            codes = {item.code for item in scan_project(root)}

        self.assertIn("GIT002", codes)

    def test_reports_gitignore_with_invalid_utf8(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".gitignore").write_bytes(b"\xff\xfe")
            findings = scan_project(root)

        diagnostic = next(item for item in findings if item.code == "GIT003")
        self.assertEqual(diagnostic.severity, "warning")
        self.assertIn("UTF-8", diagnostic.recommendation)
        self.assertNotIn("GIT002", {item.code for item in findings})


if __name__ == "__main__":
    unittest.main()
