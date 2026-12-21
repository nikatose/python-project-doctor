"""Contract tests for diagnostics returned by the scanner."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_doctor.scanner import scan_project


class DiagnosticContractTests(unittest.TestCase):
    def test_diagnostics_have_unique_codes_and_complete_fields(self) -> None:
        with TemporaryDirectory() as directory:
            findings = scan_project(Path(directory))

        codes = [item.code for item in findings]
        self.assertEqual(len(codes), len(set(codes)))

        for finding in findings:
            with self.subTest(code=finding.code):
                self.assertTrue(finding.code)
                self.assertIn(finding.severity, {"info", "warning", "error"})
                self.assertTrue(finding.message.strip())
                self.assertTrue(finding.recommendation.strip())


if __name__ == "__main__":
    unittest.main()
