import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from checklist_to_markdown import to_markdown  # noqa: E402
from make_run_sheet import make_run_sheet  # noqa: E402

CASES = ROOT / "01-test-case-generator/examples/login/test-cases.csv"
SMOKE = ROOT / "02-smoke-test-checklist"
HEADER = ["id", "area", "check", "pass_when", "blocker", "result", "notes"]


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


class ChecklistTest(unittest.TestCase):
    def test_csv_shape_and_markdown_in_sync(self):
        files = list((SMOKE / "checklists").glob("*.csv"))
        self.assertEqual(len(files), 3)
        for path in files:
            with self.subTest(path.name):
                header, *rows = read(path)
                self.assertEqual(header, HEADER)
                for row in rows:
                    self.assertEqual(len(row), len(HEADER), row)
                    self.assertIn(row[4], ("Yes", "No"))
                self.assertEqual(len({r[0] for r in rows}), len(rows))
                text = path.with_suffix(".md").read_text(encoding="utf-8")
                self.assertIn(to_markdown(path), text)


class RunSheetTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name) / "smoke.csv"

    def test_copies_text_unchanged_in_order(self):
        self.assertEqual(make_run_sheet(CASES, self.out, ["TC-004", "TC-001"]), [])
        source = {r[0]: r for r in read(CASES)}
        rows = read(self.out)[1:]
        self.assertEqual([r[:11] for r in rows], [source["TC-004"], source["TC-001"]])
        self.assertEqual(rows[0][11:], ["", ""])

    def test_reports_tbd(self):
        self.assertEqual(make_run_sheet(CASES, self.out, ["TC-006"]), ["TC-006"])

    def test_rejects_bad_ids(self):
        for ids in (["TC-999"], ["TC-001", "TC-001"]):
            with self.subTest(ids), self.assertRaises(ValueError):
                make_run_sheet(CASES, self.out, ids)
        self.assertFalse(self.out.exists())

    def test_never_overwrites(self):
        self.out.write_text("results")
        with self.assertRaises(FileExistsError):
            make_run_sheet(CASES, self.out, ["TC-001"])


if __name__ == "__main__":
    unittest.main()
