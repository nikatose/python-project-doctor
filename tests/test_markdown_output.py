"""Tests for Markdown report output."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.cli import main


class MarkdownOutputTests(unittest.TestCase):
    def test_markdown_output_contains_findings_and_recommendations(self) -> None:
        with TemporaryDirectory() as directory:
            output = StringIO()
            with redirect_stdout(output):
                code = main([directory, "--format", "markdown"])

        report = output.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("# Python Project Doctor", report)
        self.assertIn("DEPENDENCIES001", report)
        self.assertIn("**Recommendation:**", report)

    def test_clean_project_has_short_markdown_report(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text(
                '[project]\nname = "sample"\nversion = "1.0.0"\n'
            )
            (root / "README.md").write_text("# Sample\n")
            (root / ".gitignore").write_text("__pycache__/\n")
            tests = root / "tests"
            tests.mkdir()
            (tests / "test_sample.py").write_text("def test_example(): pass\n")
            (root / ".venv").mkdir()
            output = StringIO()
            with redirect_stdout(output):
                code = main([directory, "--format", "markdown"])

        self.assertEqual(code, 0)
        self.assertEqual(output.getvalue().strip(), "# Python Project Doctor\n\nNo issues found.")


if __name__ == "__main__":
    unittest.main()
