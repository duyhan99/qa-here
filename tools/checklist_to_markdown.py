"""Print a checklist CSV as a Markdown table. Usage: python checklist_to_markdown.py FILE"""
import csv
import sys


def to_markdown(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    lines = ["| | ID | Area | Check | Pass when | Blocker |", "|---|---|---|---|---|---|"]
    for r in rows:
        cells = (r["id"], r["area"], r["check"], r["pass_when"], r["blocker"])
        lines.append("| ☐ | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")
    print(to_markdown(sys.argv[1]), end="")
