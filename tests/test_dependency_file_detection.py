"""Tests for supported dependency and project configuration filenames."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.scanner import DEPENDENCY_FILES, scan_project


class DependencyFileDetectionTests(unittest.TestCase):
    def test_each_supported_filename_satisfies_dependency_check(self) -> None:
        for filename in DEPENDENCY_FILES:
            with self.subTest(filename=filename), TemporaryDirectory() as directory:
                root = Path(directory)
                (root / filename).write_text("# project configuration\n")

                codes = {item.code for item in scan_project(root)}

                self.assertNotIn("DEPENDENCIES001", codes)


if __name__ == "__main__":
    unittest.main()
