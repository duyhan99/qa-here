# 03 - Bug Report Template

A bug report template, a severity guide, and two prompts that turn rough notes into a report a developer can reproduce.

| File | Use it to |
|---|---|
| [Bug report template](bug-report.md) | Write a report by hand. Paste it into GitHub, or copy the sections into Jira |
| [Severity and priority](severity-priority.md) | Pick a severity, and keep it apart from urgency |
| [Write a bug report](prompts/01-write-bug-report.md) | Turn notes or chat messages into a report |
| [Review a bug report](prompts/02-review-bug-report.md) | Find what is missing before submitting or in triage |

## How the prompts behave

- Notes can be in English, Vietnamese (with or without diacritics) or both. The report is in English unless you set `OUTPUT_LANGUAGE: Vietnamese`.
- Facts you did not give are written as `MISSING`, never filled in.
- Several bugs in one note become separate reports.
- A guess about the cause goes in Notes. It is not reported as a fact.
- A deadline does not raise severity.

## Privacy

The prompts hide passwords, tokens and personal data in the report, but the AI service still receives whatever you paste. Remove secrets first.

## Example

[`examples/login-lock`](examples/login-lock/) turns a messy Vietnamese chat message into a report for case TC-008 of the [module 01 login example](../01-test-case-generator/examples/login/).
