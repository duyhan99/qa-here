# 06 - AI for QA Engineer Guide

What AI is good for in testing, where it goes wrong, and how to check its work. The examples come from building this toolkit, using one AI assistant (Claude) and small, made-up features. Expect other tools and larger products to behave differently.

## The short version

1. AI drafts, you decide. Your name is on the result.
2. Give it the requirement. Without one, it can only guess.
3. Make it say "I don't know". `TBD` and `MISSING` are useful answers.
4. Check facts against the source, not against how confident the text sounds.
5. Never paste what you are not allowed to share.

## Where it helps

| Task | What you get | Your job | Module |
|---|---|---|---|
| Review a requirement | Questions you may not have thought of | Drop the ones already answered | [01](../01-test-case-generator/) |
| Draft test cases | Broad coverage quickly | Remove invented and low-value cases | [01](../01-test-case-generator/) |
| Pick smoke cases | A short set with reasons | Decide what really blocks a release | [02](../02-smoke-test-checklist/) |
| Clean up bug notes | A clear, structured report | Reproduce it from the written steps | [03](../03-bug-report-template/) |
| Draft a test plan | Risks and conflicts made visible | Set dates, effort and priorities | [04](../04-test-plan-template/) |
| Write test code | Working code in your project's style | Make each test fail once on purpose | [05](../05-python-automation-starter/) |

Its most useful output was often a question or a conflict, not a document:

- A release note said a message had changed, while the test case still expected the old text.
- Login was about to ship without "forgot password", which leaves some customers with no way back in.
- "khach demo sang thu 6" could mean a demo on Friday morning, or one moved to Friday.

## Where it goes wrong

All of these happened while building this toolkit.

| What happened | Why it matters | What to do |
|---|---|---|
| It wrote its own assumption as an expected result | A tester would report a bug, or miss one, based on a guess | Require `TBD` plus a question number |
| With both login fields empty, one run asked which message appears. A later run, after a small prompt change, assumed the answer | The same task can give a different answer each time | Review every run. Do not trust a prompt because it worked once |
| A test case opened a new private window, which could itself reset the counter being tested | The case could pass while the feature is broken | Ask: could this pass if the feature did not work? |
| A test case could only run after another one had passed | One failure hides the next, and nobody can run the case alone | Require every case to set up its own state |
| It hid a deliberately wrong password as if it were a secret | The developer lost data needed to reproduce the bug | Compare the report with your original notes |
| It gave effort in person-days with nothing to base it on | A guess can end up in a schedule | Replace it with your own estimate |
| A generated test only checked that a page was *not* shown | A blank page would pass too | Check for something that must be there as well |

## How to check its work

**Five questions for any output**

1. Where does this fact come from? Find it in the requirement or your notes.
2. What is missing? Go through the requirement line by line, not the AI's summary of it.
3. Could this test pass while the feature is broken?
4. Are the UI texts exactly the same as on screen, including Vietnamese diacritics?
5. Would I sign this if nobody had told me AI wrote it?

**Use a second opinion.** Paste the result into a new chat with a review prompt. In the [login example](../01-test-case-generator/examples/login/) this found real problems in the first draft. The reviewer can be wrong too, so check its evidence.

**Let scripts check what scripts can.** Formats, IDs, string lengths and whether code runs need no human eye. Whether an expected result is *right* does.

## Writing a prompt that works for QA

| Part | Example |
|---|---|
| Role and reader | "Test cases that another tester can run without asking you anything" |
| Source | "Use only the input" |
| What to do when unsure | "Write TBD (Q1). Never put an assumption here" |
| Limits | "Do not exceed 25 cases" |
| Exact output | Column names and allowed values |
| The input, clearly separated | Between triple quotes, at the end |

When a result is wrong, find out which instruction was missing, fix the prompt, and run it again. Fixing only the output means fixing it again next time.

## Working in Vietnamese and English

- You can paste Vietnamese requirements as they are. Notes without diacritics worked too, but they are more ambiguous, so read the AI's restatement first.
- Keep UI texts in the original language. A test that looks for "Log in" fails on a button named "Đăng nhập".
- If the team reads English, ask for English output, but keep the original sentence next to any unclear point.

## Data and privacy

Before you paste, ask: **would I be allowed to email this to someone outside the company?** If not, do not paste it unless your company has approved the tool for that kind of data.

| Do not paste | Use instead |
|---|---|
| Real customer names, phone numbers, emails, orders | Made-up data, such as addresses at `example.com` |
| Passwords, tokens, API keys, cookies | A placeholder such as `{{valid_token}}` |
| Production logs and database exports | A few lines, cleaned by hand |
| Private source code, contracts, unreleased plans | Ask your manager or security team first |

- Asking the AI to hide secrets is not protection. It has already received them.
- Check screenshots as well. They often show names, emails or tokens in the address bar.
- If you paste a secret by accident, treat it as leaked: change it, and tell whoever owns it.
- Text you paste can contain instructions, for example inside a web page or a customer ticket. Be extra careful with AI tools that can act on their own, such as sending messages or running commands.

## What to keep for yourself

- The release recommendation
- Severity disputes and priorities
- Exploratory testing: noticing that something *feels* wrong
- Asking the PO the uncomfortable question
- Anything where a mistake hurts someone and nobody would notice

## Try the whole flow

Use one small, real feature with no confidential data.

1. Review the requirement with [prompt 01](../01-test-case-generator/prompts/01-review-requirement.md), and get answers from your BA or PO.
2. Draft a [one-page test plan](../04-test-plan-template/).
3. [Generate test cases](../01-test-case-generator/prompts/02-generate-test-cases.md), then [review them](../01-test-case-generator/prompts/03-review-coverage.md) in a new chat.
4. When the open questions are answered, [fill in the answers](../01-test-case-generator/prompts/05-fill-in-answers.md).
5. Pick a [smoke set](../02-smoke-test-checklist/) and run it.
6. Write up one bug with [module 03](../03-bug-report-template/).
7. Automate two or three stable cases with [module 05](../05-python-automation-starter/).

At each step, note what you had to correct and how long it took compared with doing it by hand. After a few features, those notes will tell you where AI really saves your team time.
