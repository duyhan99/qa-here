import csv
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from validate_test_cases import COLUMNS, validate  # noqa: E402

GOOD = {
    "id": "TC-001", "title": "Valid login", "type": "Positive", "priority": "High",
    "technique": "EP", "preconditions": "None", "steps": '1. Open page | 2. Click "Đăng nhập"',
    "test_data": "None", "expected_result": "TBD (Q1)", "requirement_ref": "AC1; AC4",
    "automation": "Yes",
}


class ValidateTest(unittest.TestCase):
    def check(self, *rows, header=COLUMNS, encoding="utf-8"):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.csv"
            with open(path, "w", encoding=encoding, newline="") as f:
                csv.writer(f).writerows([header, *rows])
            return validate(path)

    def row(self, **changes):
        return list({**GOOD, **changes}.values())

    def test_valid_file(self):
        self.assertEqual(self.check(self.row()), [])

    def test_own_requirement_ids_and_several_questions(self):
        row = self.row(requirement_ref="US-12.1; REQ-LOGIN-02", expected_result="TBD (Q1; Q2)")
        self.assertEqual(self.check(row), [])

    def test_vietnamese_output_on_a_windows_code_page(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.csv"
            with open(path, "w", encoding="utf-8", newline="") as f:
                csv.writer(f).writerows([COLUMNS, self.row(type="Tích cực")])
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools/validate_test_cases.py"), str(path)],
                capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252"},
            )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Tích cực", result.stdout.decode("utf-8"))

    def test_excel_bom(self):
        self.assertEqual(self.check(self.row(), encoding="utf-8-sig"), [])

    def test_bad_values(self):
        for change in (
            {"id": "1"}, {"title": " "}, {"type": "Happy"}, {"priority": "P1"},
            {"technique": "Magic"}, {"automation": "true"}, {"steps": "Open page"},
            {"steps": "1. Open | 3. Click"}, {"expected_result": "TBD"},
            {"requirement_ref": "Login"},
        ):
            with self.subTest(change):
                self.assertEqual(len(self.check(self.row(**change))), 1)

    def test_duplicate_id(self):
        self.assertIn("duplicate id", self.check(self.row(), self.row())[0])

    def test_wrong_shape(self):
        self.assertIn("header", self.check(self.row(), header=["id"])[0])
        self.assertIn("cells", self.check(["TC-001", "short"])[0])
        self.assertEqual(self.check(), ["no test cases found"])

    def test_shipped_examples(self):
        files = list(ROOT.glob("*/examples/**/test-cases.csv"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(path.name):
                self.assertEqual(validate(path), [])


if __name__ == "__main__":
    unittest.main()
