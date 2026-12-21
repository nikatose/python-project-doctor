"""Tests for CLI error stream behavior."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.cli import main


class CliErrorStreamTests(unittest.TestCase):
    def test_invalid_path_writes_error_to_stderr(self) -> None:
        with TemporaryDirectory() as directory:
            missing = str(Path(directory) / "missing")
            stdout = StringIO()
            stderr = StringIO()

            with redirect_stdout(stdout), redirect_stderr(stderr):
                code = main([missing])

        self.assertEqual(code, 2)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("Error:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
