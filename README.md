# AI-Powered QA Toolkit

Prompts, templates and a Python starter kit that take one feature from requirement to automated test.

Written in English. The prompts also accept requirements in Vietnamese, or in a mix of Vietnamese and English.

| # | Module | Status |
|---|---|---|
| 01 | [Test Case Generator Prompt Pack](01-test-case-generator/) | Ready |
| 02 | [Smoke Test Checklist](02-smoke-test-checklist/) | Planned |
| 03 | [Bug Report Template](03-bug-report-template/) | Planned |
| 04 | [Test Plan Template](04-test-plan-template/) | Planned |
| 05 | [Python Automation Starter Kit](05-python-automation-starter/) | Planned |
| 06 | [AI for QA Engineer Guide](06-ai-for-qa-guide/) | Planned |

## Quick start

1. Open [`02-generate-test-cases.md`](01-test-case-generator/prompts/02-generate-test-cases.md).
2. Copy the prompt into your AI assistant and paste your requirement at the end.
3. Save the CSV it returns, then check it (Python 3.9+, nothing to install):

```bash
python tools/validate_test_cases.py my-test-cases.csv
```

## Before you paste

Remove customer data, credentials and anything your company does not allow in external AI tools.
AI output is a draft. A QA engineer reviews it before it is used.
