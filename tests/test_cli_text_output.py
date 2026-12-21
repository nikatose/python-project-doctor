"""Tests for the default human-readable CLI report."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.cli import main


class CliTextOutputTests(unittest.TestCase):
    def test_text_report_includes_finding_and_recommendation(self) -> None:
        with TemporaryDirectory() as directory:
            output = StringIO()
            with redirect_stdout(output):
                code = main([directory])

        report = output.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("[WARNING] DEPENDENCIES001:", report)
        self.assertIn("Recommendation:", report)
        self.assertIn("Summary:", report)

    def test_clean_project_has_clear_text_summary(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text("[project]\nname = 'sample'\n")
            (root / "README.md").write_text("# Sample\n")
            (root / ".gitignore").write_text("__pycache__/\n")
            (root / "tests").mkdir()
            (root / "tests" / "test_sample.py").write_text("def test_sample(): pass\n")
            (root / ".venv").mkdir()

            output = StringIO()
            with redirect_stdout(output):
                code = main([directory])

        self.assertEqual(code, 0)
        self.assertEqual(
            output.getvalue(),
            "No issues found. Your project passed the initial checks.\n\n"
            "Summary: 0 finding(s).\n",
        )


if __name__ == "__main__":
    unittest.main()
