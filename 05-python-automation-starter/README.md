# 05 - Python Automation Starter Kit

A small pytest project with browser tests (Playwright) and API tests (requests). It includes a demo shop that runs on your computer, so the tests work before you connect them to a real product.

## Setup

You need Python 3.10 or newer. It is tested with Chromium on Linux, Windows and macOS after every change. From this folder:

```bash
python -m venv .venv
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

Or on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Then install and run:

```bash
pip install -r requirements.txt
```

```bash
python -m playwright install chromium
```

```bash
pytest
```

## Useful commands

| Command | What it does |
|---|---|
| `pytest -m smoke` | Runs the short smoke set |
| `pytest --headed --slowmo 500` | Shows the browser, slowed down |
| `pytest --case-report` | Lists which test cases are automated, ready, or waiting for an answer |
| `pytest --demo-bug no-lock` | Breaks account locking, so you can see tests fail |
| `pytest --demo-bug order-leak` | Lets customers read each other's orders |
| `python -m demo_app.server` | Starts the demo shop to try by hand |

Failed browser tests save a screenshot in `test-results/`.

## Linked to your test cases

Each login test names the case it covers:

```python
@pytest.mark.case("TC-008")
def test_fifth_wrong_password_locks(demo, login_page):
```

The IDs come from the [module 01 CSV](../01-test-case-generator/), set as `case_file` in `pytest.ini`. The run stops if an ID does not exist, or if its expected result is still `TBD`: a test without an agreed result would only confirm what the app already does.

## What is where

| Path | Content |
|---|---|
| `tests/` | The tests |
| `pages/` | One class per screen, so a changed button is fixed in one place |
| `api/` | A thin API client |
| `conftest.py` | Shared setup: demo app, clean data, logged-in clients |
| `case_file.py` | Reads the test case CSV |
| `demo_app/` | The practice shop. Not secure code, do not reuse it |
| `prompts/` | [A prompt](prompts/01-automate-test-case.md) that turns CSV rows into tests, with [an example](examples/ai-generated/) |

Where the requirement was silent, the demo makes its own choice, for example what it shows while an account is locked. The tests do not check those choices.

## Use it for your own product

1. Point `case_file` in `pytest.ini` to your CSV, or delete the line.
2. Write page classes for your screens and change the API client to your endpoints.
3. Replace the `demo` fixture with your own way to create and reset test data.
4. Run with `pytest --base-url https://staging.example.com`. Tests that need the demo app are skipped.

Keep passwords and tokens in environment variables, never in the code. Test only systems you have permission to test.

If a test finds a bug, report it with [module 03](../03-bug-report-template/).
