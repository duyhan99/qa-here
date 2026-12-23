"""Put changed and new test cases into an existing file, matched by ID.

Usage: python merge_test_cases.py CASES.csv CHANGES.csv OUTPUT.csv
"""
import csv
import sys

from validate_test_cases import COLUMNS, validate


def read_cases(path):
    problems = validate(path)
    if problems:
        raise ValueError(f"fix {path} first: {problems[0]}")
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {row["id"]: row for row in csv.DictReader(f)}


def merge(source, changes, output):
    """Write the merged file. Return (changed IDs, new IDs)."""
    cases, updates = read_cases(source), read_cases(changes)
    changed = [i for i in updates if i in cases and updates[i] != cases[i]]
    new = [i for i in updates if i not in cases]
    cases.update(updates)
    # "x" mode refuses to overwrite, so the original is always there to compare
    with open(output, "x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, COLUMNS, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(cases.values())
    return changed, new


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    try:
        changed, new = merge(*sys.argv[1:])
    except FileExistsError:
        print(f"{sys.argv[3]} already exists; choose another name")
        return 1
    except (OSError, ValueError) as error:
        print(error)
        return 1
    print(f"Changed {len(changed)}: {' '.join(changed)}")
    print(f"New {len(new)}: {' '.join(new)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
