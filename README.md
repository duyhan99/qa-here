# AI-Powered QA Toolkit

[![Tests](https://github.com/duyhan99/qa-here/actions/workflows/tests.yml/badge.svg)](https://github.com/duyhan99/qa-here/actions/workflows/tests.yml)

Copy-and-paste AI prompts, QA templates and a small Python automation project. Together they take a feature from requirement to automated test.

- **For** manual testers, automation testers and QA leads.
- **Works with** any AI chat assistant you can paste text into. The prompts have been tried with Claude only.
- **Languages:** everything is written in English. You can paste requirements and notes in English, Vietnamese or both.

## See what it does

You paste a requirement:

> AC4: Nhập sai mật khẩu 5 lần liên tiếp thì khóa tài khoản 15 phút và hiển thị "Tài khoản tạm khóa, vui lòng thử lại sau 15 phút".

You get test cases, with the on-screen text left as it is (some columns are hidden here):

| ID | Title | Expected result |
|---|---|---|
| TC-008 | 5th wrong password locks the account | On the 5th attempt "Tài khoản tạm khóa, vui lòng thử lại sau 15 phút" is displayed |
| TC-013 | Account state at exactly 15:00 | TBD (Q2) |

`TBD (Q2)` means the requirement does not say, so the AI asks a question instead of inventing an answer. [See the full example](01-test-case-generator/examples/login/).

## Start here

You do not need to install anything to use the prompts and templates.

| I want to... | Open |
|---|---|
| Find gaps in a requirement | [Review a requirement](01-test-case-generator/prompts/01-review-requirement.md) |
| Write test cases | [Generate test cases](01-test-case-generator/prompts/02-generate-test-cases.md) |
| Check test cases I already have | [Review coverage](01-test-case-generator/prompts/03-review-coverage.md) |
| Decide what to run on a new build | [Smoke checklists](02-smoke-test-checklist/) |
| Turn messy notes into a bug report | [Write a bug report](03-bug-report-template/prompts/01-write-bug-report.md) |
| Plan testing for a release | [Test plan templates](04-test-plan-template/) |
| Learn test automation with Python | [Starter kit](05-python-automation-starter/) |
| Generate test cases from the command line | [QA agent](07-qa-agent/) |
| Know when not to trust AI | [AI for QA guide](06-ai-for-qa-guide/) |

**How to use a prompt**

1. Open the prompt file and copy the text in the box.
2. Paste it into your AI assistant.
3. Replace each `[paste ... here]` with your own content, then send.
4. Go through "Check the answer" at the bottom of the prompt file.

## What is inside

| Module | Contents |
|---|---|
| [01 - Test Case Generator](01-test-case-generator/) | 5 prompts, from reviewing a requirement to filling in answers from your BA or PO |
| [02 - Smoke Test Checklist](02-smoke-test-checklist/) | Web, mobile and API checklists, and a prompt that picks smoke cases from your own tests |
| [03 - Bug Report Template](03-bug-report-template/) | Report template, severity guide, and prompts to write and review reports |
| [04 - Test Plan Template](04-test-plan-template/) | One-page and full templates, and a prompt that drafts either one |
| [05 - Python Automation Starter Kit](05-python-automation-starter/) | Browser and API tests with pytest and Playwright, plus a demo shop to practise on |
| [06 - AI for QA Engineer Guide](06-ai-for-qa-guide/) | Where AI helps, mistakes it really made here, and how to check its work |
| [07 - QA Agent](07-qa-agent/) | A Python command that runs the test case prompts for you, checks the result and applies answers later. Can read Jira tickets. Needs a paid API account, Claude or DeepSeek |

Each module works alone. To use them together on one feature, follow [Try the whole flow](06-ai-for-qa-guide/README.md#try-the-whole-flow).

## Optional: scripts for test case files

These help when you save test cases as CSV. You need Python 3.10 or newer and nothing else. [Download this repository](https://github.com/duyhan99/qa-here/archive/refs/heads/main.zip) or clone it, then run the scripts from its main folder.

**Check the format** of a file:

```bash
python tools/validate_test_cases.py my-test-cases.csv
```

**Merge** changed or new cases into a file:

```bash
python tools/merge_test_cases.py my-test-cases.csv changes.csv my-test-cases-v2.csv
```

**Copy chosen cases** into a sheet for a test run:

```bash
python tools/make_run_sheet.py my-test-cases.csv my-smoke.csv TC-001 TC-002
```

On macOS or Linux, use `python3` if `python` is not found. The merge and copy scripts never overwrite an existing file.

## Before you paste anything into an AI tool

- Remove customer data, passwords, tokens and anything your company does not allow outside.
- Treat every answer as a draft. AI can miss cases and state guesses as facts, so a QA engineer has to review it.

## Found a problem?

[Open an issue](https://github.com/duyhan99/qa-here/issues) and say which file you used, what you expected and what you got. Remove confidential details first.
