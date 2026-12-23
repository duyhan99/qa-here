"""Copy chosen test cases into a run sheet, in the order given.

Usage: python make_run_sheet.py CASES.csv OUTPUT.csv TC-001 TC-004 ...
"""
import csv
import re
import sys
from pathlib import Path

from validate_test_cases import COLUMNS, validate


def make_run_sheet(source, output, ids):
    """Write the run sheet. Raise ValueError if a case cannot be used."""
    problems = validate(source)
    if problems:
        raise ValueError("fix the test case file first: " + problems[0])
    with open(source, encoding="utf-8-sig", newline="") as f:
        cases = {row["id"]: row for row in csv.DictReader(f)}

    unknown = [i for i in ids if i not in cases]
    if unknown:
        raise ValueError("not in the file: " + ", ".join(unknown))
    if len(set(ids)) != len(ids):
        raise ValueError("the same ID is listed twice")
    # "x" mode refuses to overwrite a sheet that may already hold results
    with open(output, "x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, COLUMNS + ["result", "notes"])
        writer.writeheader()
        writer.writerows(cases[i] for i in ids)
    return [i for i in ids if re.search(r"TBD \(Q", cases[i]["expected_result"])]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    source, output, *ids = sys.argv[1:]
    try:
        undecided = make_run_sheet(source, output, ids)
    except FileExistsError:
        print(f"{output} already exists; choose another name")
        return 1
    except (OSError, ValueError) as error:
        print(error)
        return 1
    print(f"Wrote {len(ids)} cases to {Path(output).name}")
    if undecided:
        print("Warning: expected result still has TBD: " + ", ".join(undecided))
    return 0


if __name__ == "__main__":
    sys.exit(main())
