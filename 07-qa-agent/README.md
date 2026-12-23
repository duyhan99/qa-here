# 07 - QA Agent

A Python command that runs the [module 01](../01-test-case-generator/) prompts for you: it generates test cases, checks them, has the AI correct its mistakes, and fills in answers when your BA or PO replies.

You can do the same by copying and pasting the prompts. Use this if you are comfortable with Python and do it often.

```text
generate:  requirement -> AI -> check -> save test cases + questions.md
                          ^        |
                          +--------+  problems are sent back, 3 attempts at most

resume:    your answers in questions.md -> AI -> check -> merge -> new version
```

The steps are fixed in code and the AI only writes the content. Strictly speaking this is a workflow, not an autonomous agent.

## Setup

You need Python 3.10 or newer and a Claude API account. API use is billed separately from a Claude subscription. From this folder:

```bash
pip install -r requirements.txt
```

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

The requirement, test cases and answers are sent to the Claude API. Remove customer data and secrets, and check that your company allows it. Run folders are ignored by git, because they contain your requirements.

## Tests

The tests use a fake model, so they are free and need no account:

```bash
python -m unittest discover -s tests
```
