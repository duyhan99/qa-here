# 02 - Smoke Test Checklist

Ready-made smoke checklists, plus a prompt that picks smoke cases from your own test cases.

A smoke test answers one question: **is this build stable enough to test further or release?** Keep it short enough to run on every build.

## Checklists

| Platform | Read | Edit in Excel or Google Sheets |
|---|---|---|
| Web | [web.md](checklists/web.md) | [web.csv](checklists/web.csv) |
| Mobile | [mobile.md](checklists/mobile.md) | [mobile.csv](checklists/mobile.csv) |
| API | [api.md](checklists/api.md) | [api.csv](checklists/api.csv) |

They are starting points. Delete what does not apply, and replace "most important user journey" with your real one, such as "buy one product with a card".

**Decision rule:** if a check with `Blocker = Yes` fails, stop and report No-go. If only `Blocker = No` checks fail, log the bugs and let the team decide.

Use test accounts and sandbox integrations. Do not create, update or delete real data in production.

If you change a checklist CSV, print the new Markdown table and paste it over the old one. A test checks that the two match:

```bash
python tools/checklist_to_markdown.py 02-smoke-test-checklist/checklists/web.csv
```

## Pick smoke cases from your own tests

1. Run [Select smoke cases](prompts/01-select-smoke-cases.md) on a CSV from [module 01](../01-test-case-generator/). Add release changes if you have them, in English or Vietnamese.
2. Copy the chosen IDs into a run sheet, from the repository root:

```bash
python tools/make_run_sheet.py my-test-cases.csv my-smoke.csv TC-001 TC-002
```

The script copies the original cases and adds empty `result` and `notes` columns. It warns about cases that still have `TBD`, and it does not overwrite an existing file.

If a case fails, report it with [module 03](../03-bug-report-template/).

## Example

[`examples/login`](examples/login/) picks 6 smoke cases out of the 30 login cases.
