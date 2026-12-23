# Example: login

A Vietnamese requirement taken through prompts 02 and 03. The prompts have been improved since, so your results will differ.

| File | Content |
|---|---|
| [`requirement.vi.md`](requirement.vi.md) | Input. Some gaps are deliberate |
| [`ai-output.md`](ai-output.md) | Answer to prompt 02, unedited |
| [`ai-review.md`](ai-review.md) | Answer to prompt 03 in a new chat, unedited |
| [`test-cases.csv`](test-cases.csv) | Final set: 30 cases after the decisions below |

## What the AI got right

- It understood the Vietnamese text and kept every UI message in Vietnamese.
- It asked about gaps, such as the state at exactly 15:00, instead of guessing.
- The boundary passwords have the stated lengths. This was checked with a script; do not assume it.

## What had to change

| Case | Problem in the first draft | Decision |
|---|---|---|
| TC-006 | Assumed both messages appear when both fields are empty. AC3 describes each field separately | Changed to `TBD (Q11)` |
| TC-010 | Opened a new private window, which could itself reset the failure count | Took the fix from the review |
| TC-012, TC-013 | Lock time was measured from when the message appears, too loose for a 1-second boundary | Took the fix: controlled server clock |
| TC-023 | Tested letter case and spaces together, so a failure would not show the cause | Split into TC-023 and TC-026 |
| TC-027 to TC-030 | Missing: attempts during the lock, two devices, unregistered email | Added from the review |

The review also suggested TC-031 to TC-035. They were left out to keep the set small. Add them if your answer to Q4 makes them relevant.

## Open questions

Q1 to Q8 are in `ai-output.md`; Q9 and Q10 are in `ai-review.md`. One was added by hand:

- **Q11 (AC3):** When both fields are empty, are both messages shown, or only one?

The set is not ready to run in full until the `TBD` results are answered.
