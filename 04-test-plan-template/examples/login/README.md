# Example: one-page plan for login

| File | Content |
|---|---|
| [`notes.vi.txt`](notes.vi.txt) | Input: made-up meeting notes, without diacritics |
| [`ai-output.md`](ai-output.md) | Answer to the prompt, unedited. The [login requirement](../../../01-test-case-generator/examples/login/requirement.vi.md) was pasted as REQUIREMENT |

## What it got right

- The PO asked to "test everything". The plan says this does not fit two testers, one of them off on Wednesday, and lists what to cut first.
- "khach demo sang thu 6" can mean the demo is on Friday morning, or was moved to Friday. The AI asked instead of choosing.
- It flagged that releasing without "forgot password" leaves locked-out customers with no way back in.

## What to correct before using it

- The effort figures are guesses. Replace them with your own.
- Checking access to order pages goes beyond the five criteria. It is marked `(proposed)`: accept it or cut it.
- It is longer than one page. Shorten the risk table once the team has agreed on it.
