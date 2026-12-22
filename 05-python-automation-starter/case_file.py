"""Reads the test case CSV described in module 01."""
import csv


def load_cases(path):
    """Return {id: row}. utf-8-sig also reads files saved by Excel."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {row["id"]: row for row in csv.DictReader(f)}


def is_undecided(case):
    """True if the whole expected result is still an open question."""
    return case["expected_result"].startswith("TBD")


def coverage(cases, automated):
    """Split case IDs into groups for the case report."""
    rest = {i: c for i, c in cases.items() if i not in automated}
    ready = [i for i, c in rest.items() if not is_undecided(c) and c["automation"] == "Yes"]
    waiting = [i for i, c in rest.items() if is_undecided(c)]
    return {
        "Automated": [i for i in cases if i in automated],
        "Ready to automate": ready,
        "Waiting for an answer (TBD)": waiting,
        "Manual or undecided": [i for i in rest if i not in ready and i not in waiting],
    }
