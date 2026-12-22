# Example: smoke set for login

| File | Content |
|---|---|
| [`release-changes.vi.txt`](release-changes.vi.txt) | Input: a made-up release note, mostly without diacritics |
| [`ai-output.md`](ai-output.md) | Answer to the prompt, unedited. The [30 login cases](../../../01-test-case-generator/examples/login/test-cases.csv) were pasted as TEST CASES |
| [`run-sheet.csv`](run-sheet.csv) | The 6 chosen cases, created with `make_run_sheet.py` |

## What to look at

- The release note says the empty-email message changed, but TC-004 still expects the old text. The AI pointed this out. Update TC-004 before running it.
- The new "Quên mật khẩu" button has no test case. It is listed as a gap, not covered up.
- TC-009 has a `TBD` message, but still has a clear pass or fail result: "Tổng quan" must not open.
