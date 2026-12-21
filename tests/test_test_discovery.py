"""Tests for test-file discovery diagnostics."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.scanner import scan_project


class TestDiscoveryTests(unittest.TestCase):
    def test_warns_when_tests_directory_has_no_test_files(self) -> None:
        with TemporaryDirectory() as directory:
            tests_dir = Path(directory) / "tests"
            tests_dir.mkdir()
            (tests_dir / "helpers.py").write_text("VALUE = 1\n")

            codes = {item.code for item in scan_project(Path(directory))}

        self.assertIn("TESTS002", codes)

    def test_ignores_generated_directories_when_searching_for_tests(self) -> None:
        with TemporaryDirectory() as directory:
            generated = Path(directory) / "tests" / ".pytest_cache"
            generated.mkdir(parents=True)
            (generated / "test_cached.py").write_text("cached = True\n")

            codes = {item.code for item in scan_project(Path(directory))}

        self.assertIn("TESTS002", codes)

    def test_finds_real_tests_alongside_generated_directories(self) -> None:
        with TemporaryDirectory() as directory:
            tests_dir = Path(directory) / "tests"
            generated = tests_dir / "__pycache__"
            generated.mkdir(parents=True)
            (generated / "test_cached.py").write_text("cached = True\n")
            (tests_dir / "test_real.py").write_text("def test_example(): pass\n")

            codes = {item.code for item in scan_project(Path(directory))}

        self.assertNotIn("TESTS002", codes)

    def test_accepts_test_file_in_nested_directory(self) -> None:
        with TemporaryDirectory() as directory:
            nested = Path(directory) / "tests" / "unit"
            nested.mkdir(parents=True)
            (nested / "__init__.py").write_text("")
            (nested / "test_sample.py").write_text("def test_example(): pass\n")

            codes = {item.code for item in scan_project(Path(directory))}

        self.assertNotIn("TESTS002", codes)


if __name__ == "__main__":
    unittest.main()
