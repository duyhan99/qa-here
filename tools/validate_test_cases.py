"""Check the format of a test case CSV. Usage: python validate_test_cases.py FILE"""
import csv
import re
import sys

COLUMNS = [
    "id", "title", "type", "priority", "technique", "preconditions", "steps",
    "test_data", "expected_result", "requirement_ref", "automation",
]
ALLOWED = {
    "type": {"Positive", "Negative", "Boundary", "Security", "UI"},
    "priority": {"High", "Medium", "Low"},
    "technique": {"EP", "BVA", "Decision Table", "State Transition", "Error Guessing"},
    "automation": {"Yes", "No", "Maybe"},
}


def validate(path):
    """Return a list of problems; an empty list means the format is valid."""
    # utf-8-sig also accepts the BOM that Excel adds
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if not rows or rows[0] != COLUMNS:
        return ["header must be: " + ",".join(COLUMNS)]

    problems = []
    seen = set()
    cases = [r for r in rows[1:] if r]
    if not cases:
        return ["no test cases found"]

    for number, cells in enumerate(cases, 1):
        where = f"case {number} ({cells[0]})"
        if len(cells) != len(COLUMNS):
            problems.append(
                f"{where}: {len(cells)} cells, expected {len(COLUMNS)}; check quotes and commas"
            )
            continue
        row = dict(zip(COLUMNS, cells))
        for column, value in row.items():
            if not value.strip():
                problems.append(f"{where}: {column} is empty")
        if not re.fullmatch(r"TC-\d{3,}", row["id"]):
            problems.append(f"{where}: id must look like TC-001")
        if row["id"] in seen:
            problems.append(f"{where}: duplicate id")
        seen.add(row["id"])
        for column, allowed in ALLOWED.items():
            if row[column] not in allowed:
                problems.append(
                    f"{where}: {column} is {row[column]!r}, use one of {sorted(allowed)}"
                )
        for index, step in enumerate(row["steps"].split(" | "), 1):
            if not step.startswith(f"{index}. "):
                problems.append(f"{where}: step {index} must start with '{index}. '")
                break
        expected = row["expected_result"]
        if "TBD" in expected and not re.search(r"TBD \(Q\d+([,;] Q\d+)*\)", expected):
            problems.append(f"{where}: TBD must name an open question, like TBD (Q1)")
        # Teams keep their own IDs, such as US-12.1, so only require a number in each
        if not all(re.fullmatch(r"[\w.-]*\d[\w.-]*", ref) for ref in row["requirement_ref"].split("; ")):
            problems.append(f"{where}: requirement_ref must be IDs, like AC1 or US-12.1; US-12.2")
    return problems


def main():
    # Redirected output on Windows cannot hold Vietnamese text by default
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    try:
        problems = validate(sys.argv[1])
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        print(f"Cannot read file: {error}")
        return 2
    for problem in problems:
        print(problem)
    print(f"FAILED: {len(problems)} problem(s)" if problems else "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
