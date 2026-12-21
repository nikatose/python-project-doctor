"""Tests for the command-line interface."""

import json
from contextlib import redirect_stdout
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

    def test_strict_mode_fails_on_warnings(self) -> None:
        with TemporaryDirectory() as directory:
            code, _ = self.run_cli([directory, "--strict"])

        self.assertEqual(code, 1)

    def test_nonexistent_path_returns_error_code(self) -> None:
        with TemporaryDirectory() as directory:
            missing = str(Path(directory) / "missing")
            code, output = self.run_cli([missing])

        self.assertEqual(code, 2)
        self.assertIn("does not exist", output)


if __name__ == "__main__":
    unittest.main()
