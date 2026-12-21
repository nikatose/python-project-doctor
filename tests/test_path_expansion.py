"""Tests for user-home path expansion."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from project_doctor.scanner import scan_project


class HomeDirectoryExpansionTests(unittest.TestCase):
    def test_expands_tilde_using_home_environment_variable(self) -> None:
        with TemporaryDirectory() as directory:
            with patch.dict(os.environ, {"HOME": directory}):
                findings = scan_project(Path("~"))

        codes = {item.code for item in findings}
        self.assertIn("DEPENDENCIES001", codes)
        self.assertIn("TESTS001", codes)


if __name__ == "__main__":
    unittest.main()
