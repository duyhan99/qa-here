# Example: tests written by the prompt

[`ai-output.md`](ai-output.md) is the unedited answer to the [prompt](../../prompts/01-automate-test-case.md) for TC-010, TC-013, TC-022 and TC-027.

- The three new tests passed on the demo app without edits.
- TC-010 and TC-027 also failed when the matching rule was broken on purpose, which shows they check something.
- TC-013 was refused, because its expected result is still `TBD`.
- TC-022 is weak: it only checks that the dashboard is hidden, which is also true if the page is blank. Strengthen it once Q7 is answered.

The tests are not in `tests/`. Paste them in as an exercise, then run `pytest --case-report` and watch the numbers change.
