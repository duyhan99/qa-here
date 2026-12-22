# Example: account is not locked

| File | Content |
|---|---|
| [`notes.vi.txt`](notes.vi.txt) | Input: a chat message, partly without diacritics. The bug and the phone number are made up |
| [`ai-output.md`](ai-output.md) | Answer to prompt 01, unedited. The [login requirement](../../../01-test-case-generator/examples/login/requirement.vi.md) was pasted as REQUIREMENT |

## What to look at

- The message asks for Critical because of a demo. The report judges severity from impact and leaves the demo for triage.
- The two-tab theory is in Notes, marked as unverified.
- The build, versions and evidence were not in the message, so they are `MISSING`.

## Before submitting

The output is a draft. The tester still has to fill in each `MISSING` item, retry with one tab, and attach evidence.
