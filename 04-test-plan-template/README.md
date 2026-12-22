# 04 - Test Plan Template

Two test plan templates, and a prompt that drafts either one from a requirement and rough notes.

| File | Use it when |
|---|---|
| [One-page plan](templates/one-page.md) | One feature or a sprint release, and the team talks every day |
| [Full plan](templates/full.md) | Several teams, a client who approves the plan, or an audit |
| [Draft a test plan](prompts/01-draft-test-plan.md) | You have a requirement and notes, and want a first draft |

Start with one page. Move to the full plan only when someone needs the extra sections.

## How the prompt behaves

- The requirement and notes can be in English, Vietnamese (with or without diacritics) or both. The plan is in English unless you set `OUTPUT_LANGUAGE: Vietnamese`.
- You paste the template in, so your team's own template works too.
- Names, dates and environments you did not give are written as `MISSING`.
- The AI's own suggestions are marked `(proposed)` until your team accepts them.
- If the work does not fit the time and people you have, it says so and suggests what to cut.

## Where it fits

Run it before or next to [module 01](../01-test-case-generator/). The risks in the plan tell you which test cases deserve the most effort, and which belong in the [smoke set](../02-smoke-test-checklist/).

## Example

[`examples/login`](examples/login/) turns Vietnamese meeting notes into a one-page plan.
