# 01 - Test Case Generator Prompt Pack

Five prompts that turn a requirement into reviewed test cases in CSV.

| Step | Prompt | Use it to |
|---|---|---|
| 1 | [Review requirement](prompts/01-review-requirement.md) | Find gaps and contradictions before writing tests |
| 2 | [Generate test cases](prompts/02-generate-test-cases.md) | Get test cases as CSV |
| 3 | [Review coverage](prompts/03-review-coverage.md) | Find missing, duplicate and invented cases |
| 4 | [Fill in answers](prompts/05-fill-in-answers.md) | Replace `TBD` once your BA or PO has answered |
| API | [Generate API test cases](prompts/04-generate-api-test-cases.md) | Get API test cases from an endpoint spec, in the same CSV format |

Short on time? Step 2 works alone. Run step 3 in a **new chat**, so the AI is not defending its own answer.

## Language

- Paste requirements in English, Vietnamese (with or without diacritics), or both.
- Output is English by default. Set `OUTPUT_LANGUAGE: Vietnamese` to change it. CSV headers and fixed values such as `Positive` stay in English.
- UI text is kept exactly as written: a button named `"Đăng nhập"` is never translated to "Log in", because the tester has to match the real screen.

## CSV format

| Column | Content |
|---|---|
| `id` | `TC-001`, `TC-002`, ... |
| `title` | What is checked |
| `type` | `Positive`, `Negative`, `Boundary`, `Security`, `UI` |
| `priority` | `High`, `Medium`, `Low` |
| `technique` | `EP` (equivalence partitioning), `BVA` (boundary value analysis), `Decision Table`, `State Transition`, `Error Guessing` |
| `preconditions` | State needed before step 1, or `None` |
| `steps` | `1. ... \| 2. ... \| 3. ...` in one cell |
| `test_data` | Concrete values, or `None` |
| `expected_result` | Observable result, or `TBD (Q1)` when the requirement does not say |
| `requirement_ref` | `AC1`, `AC1; AC4`, or your own IDs such as `US-12.1` |
| `automation` | `Yes`, `No`, `Maybe` |

`TBD (Q1)` points to a numbered open question. It stops the AI from inventing expected results: get the answer from your BA or PO, then use [Fill in answers](prompts/05-fill-in-answers.md).

Check a file from the repository root:

```bash
python tools/validate_test_cases.py 01-test-case-generator/examples/login/test-cases.csv
```

The validator checks format only. It cannot tell whether an expected result is right.

## Example

[`examples/login`](examples/login/) contains a Vietnamese requirement, the unedited AI output, and what had to be corrected.
