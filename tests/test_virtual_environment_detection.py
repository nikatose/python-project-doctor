"""Tests for common local virtual-environment directory names."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.scanner import VENV_DIRECTORIES, scan_project


class VirtualEnvironmentDetectionTests(unittest.TestCase):
    def test_each_supported_directory_satisfies_environment_check(self) -> None:
        for directory_name in VENV_DIRECTORIES:
            with self.subTest(directory_name=directory_name), TemporaryDirectory() as directory:
                root = Path(directory)
                (root / directory_name).mkdir()

                codes = {item.code for item in scan_project(root)}

                self.assertNotIn("ENVIRONMENT001", codes)

    def test_unrecognized_directory_name_does_not_satisfy_check(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "my-environment").mkdir()

            codes = {item.code for item in scan_project(root)}

        self.assertIn("ENVIRONMENT001", codes)


if __name__ == "__main__":
    unittest.main()
