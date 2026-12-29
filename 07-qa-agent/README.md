# 07 - QA Agent

A Python command that runs the [module 01](../01-test-case-generator/) prompts for you: it generates test cases, checks them, has the AI correct its mistakes, and fills in answers when your BA or PO replies.

You can do the same by copying and pasting the prompts. Use this if you are comfortable with Python and do it often.

```text
fetch:     Jira ticket -> requirement file for you to check (optional)

generate:  requirement -> AI -> check -> save test cases + questions.md
                          ^        |
                          +--------+  problems are sent back, 3 attempts at most

resume:    your answers in questions.md -> AI -> check -> merge -> new version
```

The steps are fixed in code and the AI only writes the content. Strictly speaking this is a workflow, not an autonomous agent.

## Setup

You need Python 3.10 or newer and a Claude API account. API use is billed separately from a Claude subscription. You can also [use DeepSeek](#use-deepseek-instead). Check your version first:

```bash
python --version
```

If it is older than 3.10, or you see `No matching distribution found for anthropic`, install a newer Python from [python.org](https://www.python.org/downloads/). Then create an environment in this folder with the new version. On macOS or Linux (replace 3.13 with your version):

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Activate the environment again whenever you open a new terminal.

Sign in with the [ant CLI](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart), or set an API key instead:

```bash
ant auth login   # or set ANTHROPIC_API_KEY
```

Choose a model ID from the [models page](https://platform.claude.com/docs/en/about-claude/models/overview) and put it in `QA_AGENT_MODEL`. On macOS or Linux:

```bash
export QA_AGENT_MODEL=your-model-id
```

On Windows PowerShell:

```powershell
$env:QA_AGENT_MODEL = "your-model-id"
```

## Use DeepSeek instead

DeepSeek offers an API in the same format as Claude's, so only the settings change. This setup follows the [DeepSeek documentation](https://api-docs.deepseek.com/guides/anthropic_api/) and **has not been tried with a real DeepSeek account yet**. If it fails, please open an issue with the error message, without your key.

Create a key on the DeepSeek platform, then set these in a new terminal. On macOS or Linux:

```bash
export ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic
export ANTHROPIC_API_KEY=your-deepseek-key
export QA_AGENT_MODEL=deepseek-flash
```

On Windows PowerShell:

```powershell
$env:ANTHROPIC_BASE_URL = "https://api.deepseek.com/anthropic"
$env:ANTHROPIC_API_KEY = "your-deepseek-key"
$env:QA_AGENT_MODEL = "deepseek-flash"
```

Always add `--no-fallback`, because fallback is a Claude feature:

```bash
python qa_agent.py --no-fallback generate ../01-test-case-generator/examples/login/requirement.vi.md --out runs/login-deepseek
python qa_agent.py --no-fallback resume runs/login-deepseek
```

- **Go back to Claude:** close that terminal. The settings last only as long as it is open.
- **Compare before you switch:** prices change, so check the current [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing/) and [Claude](https://platform.claude.com/docs/en/about-claude/pricing) prices, including the smaller Claude models. Run the same requirement on each and look for missing cases, and for guesses where `TBD` should be.
- **Privacy:** your requirement goes to DeepSeek, whose [privacy policy](https://cdn.deepseek.com/policies/en-US/deepseek-privacy-policy.html) says personal data is stored in China. Ask your company before using real requirements.

## Read a Jira ticket

Optional, for Jira Cloud (`https://your-site.atlassian.net`). `fetch` saves one ticket as a requirement file. It only reads from Jira, does not use the AI, and needs no AI key.

**1. Create a token** in your [Atlassian account security settings](https://id.atlassian.com/manage-profile/security/api-tokens). Choose the token with scopes, select Jira and only the scope `read:jira-work`, so the token cannot change anything. A token without scopes also works, but it can do everything your account can. Tokens expire, so note the date.

**2. Set these.** On macOS or Linux:

```bash
export JIRA_SITE=https://your-site.atlassian.net
export JIRA_EMAIL=you@example.com
export JIRA_API_TOKEN=your-token
```

On Windows PowerShell:

```powershell
$env:JIRA_SITE = "https://your-site.atlassian.net"
$env:JIRA_EMAIL = "you@example.com"
$env:JIRA_API_TOKEN = "your-token"
```

**3. Fetch the ticket:**

```bash
python qa_agent.py fetch PROJ-123
```

If your team keeps acceptance criteria in their own field, name it:

```bash
python qa_agent.py fetch PROJ-123 --field "Acceptance Criteria"
```

**4. Check the file** `requirements/PROJ-123.md`. Remove private data, and add what is missing. Then use it in `generate` below.

The summary, type, description and the fields you name are saved. Comments are not saved, because they often contain customer data. If an important decision is only in a comment, copy it in yourself. Images, attachments and subtasks are not read either, but `fetch` tells you when there are any.

This was tested with a fake Jira, not yet with a real site. If it fails, please open an issue with the message, without your token.

## Use it

**1. Generate.** The requirement is a text or Markdown file, in English, Vietnamese or both.

```bash
python qa_agent.py generate ../01-test-case-generator/examples/login/requirement.vi.md --out runs/login
```

**2. Answer.** Open `runs/login/questions.md` and write under "Answer:". Leave a question empty if nobody knows yet. This can be days later.

**3. Resume.** Only new or changed answers are sent.

```bash
python qa_agent.py resume runs/login
```

Repeat steps 2 and 3 as answers arrive. Each run that changes cases writes a new version and keeps the old one.

| Option for `generate` | Meaning |
|---|---|
| `--ask` | Answer the questions in the terminal right away |
| `--language Vietnamese` | Language of the test cases |
| `--max-cases 40` | Upper limit, 25 by default |

Put `--no-fallback` before `generate` or `resume` if your model does not support server-side fallback. With fallback on, another model answers if the first one declines, which can happen with security test cases.

## What is in a run folder

| File | Content |
|---|---|
| `test-cases-v1.csv`, `-v2.csv`, ... | The test cases. Use the highest number |
| `questions.md` | Open questions and your answers |
| `answer-v1.md`, ... | The full AI answer, including what changed and why |
| `requirement.md`, `state.json` | What `resume` needs. Do not edit `state.json` |

## What is checked, and what is not

| Checked by code | Only you can check |
|---|---|
| CSV format and allowed values | Whether an expected result is right |
| Every criterion has a test case | Whether the AI found every criterion |
| Every `TBD` points to a listed question | Whether a question is worth asking |
| Number of cases | Whether the cases are the ones that matter |

After `resume`, "Look closely at" lists cases that changed although they were not waiting for your answers.

## Privacy

The requirement, test cases and answers are sent to the API you chose, Claude or DeepSeek. Remove customer data and secrets, and check that your company allows it. Run folders and `requirements/` are ignored by git, because they contain your requirements.

## Tests

The tests use a fake model and a fake Jira, so they are free and need no account:

```bash
python -m unittest discover -s tests
```
