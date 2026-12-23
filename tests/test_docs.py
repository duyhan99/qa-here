import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from validate_test_cases import ALLOWED, COLUMNS  # noqa: E402

PROMPTS = ROOT / "01-test-case-generator/prompts"


def read(path):
    return path.read_text(encoding="utf-8")


class DocsTest(unittest.TestCase):
    def test_links_point_to_real_files(self):
        for path in ROOT.glob("**/*.md"):
            if any(part.startswith(".") for part in path.relative_to(ROOT).parts):
                continue
            for link in re.findall(r"\]\(([^)#\s]+)", read(path)):
                if not link.startswith("http"):
                    with self.subTest(file=path.name, link=link):
                        self.assertTrue((path.parent / link).exists())

    def test_prompts_ask_for_the_format_the_validator_accepts(self):
        prompts = [p for p in PROMPTS.glob("*.md") if "CSV FORMAT" in read(p)]
        self.assertEqual(len(prompts), 4)
        for path in prompts:
            text = read(path)
            self.assertIn(",".join(COLUMNS) + "\n", text, path.name)
            for column, values in ALLOWED.items():
                with self.subTest(file=path.name, column=column):
                    line = re.search(rf"^- {column}: (.+)$", text, re.M)[1]
                    self.assertEqual(set(line.split(" | ")), values)

    def test_bug_prompts_use_the_template_headings(self):
        folder = ROOT / "03-bug-report-template"
        headings = re.findall(r"^## .+$", read(folder / "bug-report.md"), re.M)
        for path in (folder / "prompts").glob("*.md"):
            for heading in headings:
                with self.subTest(file=path.name, heading=heading):
                    self.assertIn(heading + "\n", read(path))


if __name__ == "__main__":
    unittest.main()
