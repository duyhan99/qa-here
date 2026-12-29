"""Turn a requirement into checked test cases, then fill in answers when they arrive.

    python qa_agent.py fetch PROJ-123          (optional, reads a Jira ticket)
    python qa_agent.py generate requirement.md
    python qa_agent.py resume runs/requirement
"""
import argparse
import csv
import io
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPTS = ROOT / "01-test-case-generator" / "prompts"
sys.path.insert(0, str(ROOT / "tools"))
from merge_test_cases import merge  # noqa: E402
from validate_test_cases import COLUMNS, validate  # noqa: E402

MAX_ATTEMPTS = 3

# The prompt is written for people. This asks for the same facts in a form code can check.
EXTRA_OUTPUT = """

ALSO OUTPUT, after everything else, one JSON code block:
{"criteria": ["AC1"], "questions": [{"id": "Q1", "about": "AC1", "question": "..."}]}
List every acceptance criterion ID and every open question from your answer."""


class AgentError(Exception):
    """Stops the run with a message for the user."""


# ---------- Reading prompts and answers ----------

def load_prompt(name, sections, **settings):
    """Read a prompt from module 01 and fill in its sections and settings."""
    text = (PROMPTS / name).read_text(encoding="utf-8")
    prompt = re.search(r"^````text\n(.*?)\n````$", text, re.S | re.M)[1]
    for key, value in settings.items():
        prompt, count = re.subn(rf"^{key}: .*$", lambda _: f"{key}: {value}", prompt, flags=re.M)
        if count != 1:
            raise AgentError(f"{name}: expected one {key} setting, found {count}")

    # One pass, so text the user pasted is never searched for placeholders
    filled = []

    def fill(match):
        filled.append(match[1])
        return f'{match[1]}:\n"""\n{sections[match[1]].strip()}\n"""'

    prompt = re.sub(r'^([A-Z][A-Z ]+):\n"""\n\[paste[^\n]*\n"""', fill, prompt, flags=re.M)
    if sorted(filled) != sorted(sections):
        raise AgentError(f"{name}: sections are {filled}, expected {list(sections)}")
    return prompt


def code_block(answer, language):
    blocks = re.findall(rf"^```{language}\s*\n(.*?)^```", answer, re.S | re.M)
    return blocks[-1] if blocks else None


def read_rows(csv_text):
    return list(csv.DictReader(io.StringIO(csv_text)))


def format_problems(csv_text):
    """Run the shared validator on text that is not saved yet."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "cases.csv"
        path.write_text(csv_text, encoding="utf-8")
        return validate(path)


def unknown_questions(rows, known):
    problems = []
    for row in rows:
        # Only inside TBD (...), so a button named "Q9" is not mistaken for a question
        for group in re.findall(r"TBD \(([^)]*)\)", row["expected_result"]):
            problems += [f"{row['id']}: {q} is not in the list of open questions"
                         for q in re.findall(r"Q\d+", group) if q not in known]
    return problems


def check_generated(answer, max_cases):
    """Return (problems, csv text, questions)."""
    csv_text, json_text = code_block(answer, "csv"), code_block(answer, "json")
    if csv_text is None or json_text is None:
        return ["the answer needs one csv code block and one json code block"], None, None
    try:
        data = json.loads(json_text)
        criteria = [str(c) for c in data["criteria"]]
        questions = [{k: str(q[k]) for k in ("id", "about", "question")} for q in data["questions"]]
    except (ValueError, KeyError, TypeError) as error:
        return [f"the json block is not in the requested form: {error!r}"], None, None

    problems = format_problems(csv_text)
    rows = read_rows(csv_text)
    # A broken header or row cannot be checked further. Otherwise report everything
    # at once, because each extra attempt costs money
    if not rows or any(list(row) != COLUMNS or None in row.values() for row in rows):
        return problems, None, None
    if len(rows) > max_cases:
        problems.append(f"{len(rows)} cases, but MAX_CASES is {max_cases}")
    problems += [f"json: question id {q['id']!r} must look like Q1"
                 for q in questions if not re.fullmatch(r"Q\d+", q["id"])]
    used = {ref for row in rows for ref in row["requirement_ref"].split("; ")}
    problems += [f"{c} has no test case" for c in criteria if c not in used]
    problems += [f"{ref} is used in requirement_ref but is not a criterion"
                 for ref in sorted(used - set(criteria))]
    problems += unknown_questions(rows, {q["id"] for q in questions})
    return problems, csv_text, questions


def check_changes(answer, known_questions):
    """Return (problems, csv text). The text is empty when no case needs to change."""
    csv_text = code_block(answer, "csv")
    if csv_text is None:
        return ["the answer needs one csv code block, with only the header if nothing changes"], None
    if csv_text.strip() == ",".join(COLUMNS):
        return [], ""
    problems = format_problems(csv_text)
    return problems or unknown_questions(read_rows(csv_text), known_questions), csv_text


# ---------- The loop: ask, check, let the model fix its own mistakes ----------

def ask_until_valid(llm, prompt, check):
    """Return (answer, result of check). Raise AgentError after MAX_ATTEMPTS."""
    messages = [{"role": "user", "content": prompt}]
    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(f"Asking the model (attempt {attempt} of {MAX_ATTEMPTS})...", flush=True)
        content, answer = llm.ask(messages)
        problems, *result = check(answer)
        if not problems:
            return answer, result
        print(f"  {len(problems)} problem(s), first: {problems[0]}")
        messages += [
            {"role": "assistant", "content": content},
            {"role": "user", "content": "An automatic check found these problems:\n- "
             + "\n- ".join(problems[:30])
             + "\n\nFix them without changing anything else, and send the whole answer again. "
               "If a criterion or a result is unclear, keep TBD and an open question. "
               "Do not invent an answer to pass the check."},
        ]
    raise AgentError("The model could not fix these problems:\n- " + "\n- ".join(problems[:30]))


# ---------- Files a person reads and edits ----------

def questions_text(questions):
    parts = ["# Open questions\n\nWrite each answer after \"Answer:\", in English or Vietnamese. "
             "Leave it empty if you do not know yet.\n"]
    parts += [f"## {q['id']} ({q['about']})\n\n{q['question']}\n\nAnswer:\n" for q in questions]
    return "\n".join(parts)


def read_questions(path):
    """Return {id: (question, answer)} from the edited file."""
    found = {}
    text = path.read_text(encoding="utf-8-sig")
    for block in re.split(r"^## (?=Q\d+)", text, flags=re.M)[1:]:
        head, separator, answer = block.partition("\nAnswer:")
        if not separator:
            raise AgentError(f"{path.name}: the \"Answer:\" line is missing under {block.split()[0]}")
        question = " ".join(head.split())
        found[re.match(r"Q\d+", head)[0]] = (question, answer.strip())
    return found


def save_state(folder, state):
    (folder / "state.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


# ---------- The two steps ----------

def generate(llm, requirement_path, folder, language="English", max_cases=25):
    requirement = requirement_path.read_text(encoding="utf-8-sig")
    if not requirement.strip():
        raise AgentError(f"{requirement_path} is empty")
    if folder.exists():
        raise AgentError(f"{folder} already exists. Choose another folder with --out.")

    prompt = load_prompt("02-generate-test-cases.md", {"REQUIREMENT": requirement},
                         MAX_CASES=max_cases, OUTPUT_LANGUAGE=language) + EXTRA_OUTPUT
    answer, (csv_text, questions) = ask_until_valid(
        llm, prompt, lambda text: check_generated(text, max_cases))

    folder.mkdir(parents=True)
    (folder / "requirement.md").write_text(requirement, encoding="utf-8")
    (folder / "answer-v1.md").write_text(answer, encoding="utf-8")
    # The BOM makes Excel show Vietnamese correctly
    (folder / "test-cases-v1.csv").write_text(csv_text, encoding="utf-8-sig")
    (folder / "questions.md").write_text(questions_text(questions), encoding="utf-8")
    save_state(folder, {"version": 1, "language": language, "applied": {}})
    print(f"Saved {len(read_rows(csv_text))} test cases and {len(questions)} open questions in {folder}")
    return questions


def resume(llm, folder):
    """Apply answers that are new or changed since the last run. Return True if any were."""
    try:
        state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
        requirement = (folder / "requirement.md").read_text(encoding="utf-8")
        questions = read_questions(folder / "questions.md")
    except FileNotFoundError as error:
        raise AgentError(f"{error.filename} is missing. Run generate first.") from error
    new = {q: answer for q, (_, answer) in questions.items()
           if answer and state["applied"].get(q) != answer}
    if not new:
        print("No new answers in questions.md. Nothing to do.")
        return False

    current = folder / f"test-cases-v{state['version']}.csv"
    prompt = load_prompt("05-fill-in-answers.md", {
        "REQUIREMENT": requirement,
        "OPEN QUESTIONS AND ANSWERS": "\n".join(f"{questions[q][0]}\nAnswer: {a}" for q, a in new.items()),
        "TEST CASES": current.read_text(encoding="utf-8-sig"),
    }, OUTPUT_LANGUAGE=state["language"])
    prompt += "\n\nIf no test case needs to change, still output the csv code block, with only the header."
    answer, (csv_text,) = ask_until_valid(llm, prompt, lambda text: check_changes(text, questions))

    version = state["version"] + 1
    (folder / f"answer-v{version}.md").write_text(answer, encoding="utf-8")
    if csv_text:
        before = {row["id"]: row for row in read_rows(current.read_text(encoding="utf-8-sig"))}
        with tempfile.TemporaryDirectory() as temp:
            changes = Path(temp) / "changes.csv"
            changes.write_text(csv_text, encoding="utf-8")
            output = folder / f"test-cases-v{version}.csv"
            output.unlink(missing_ok=True)  # left over if an earlier run stopped halfway
            changed, added = merge(current, changes, output)
        print(f"Changed: {' '.join(changed) or 'none'}\nNew: {' '.join(added) or 'none'}")
        surprising = [i for i in changed
                      if not set(re.findall(r"Q\d+", before[i]["expected_result"])) & set(new)]
        if surprising:
            print(f"Look closely at {' '.join(surprising)}: changed, but not waiting for these answers.")
        state["version"] = version
        print(f"Saved {output}")
    else:
        print(f"No test case had to change. See {folder / f'answer-v{version}.md'}")
    state["applied"].update(new)
    save_state(folder, state)
    return True


def fetch(jira, key, path, extra_fields=()):
    """Save a Jira ticket as a requirement file for a person to check."""
    from jira import ticket_markdown
    key = key.strip().upper()
    if not re.fullmatch(r"[A-Z][A-Z0-9_]*-[0-9]+", key):
        raise AgentError(f"{key!r} is not a ticket key like PROJ-123")
    path = path or Path("requirements") / f"{key}.md"
    if path.exists():
        raise AgentError(f"{path} already exists. Delete it or choose another file with --out.")
    text, notes = ticket_markdown(jira.issue(key, every_field=bool(extra_fields)), extra_fields)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"Saved {path}. Nothing was sent to the AI, and comments were not saved.")
    for note in notes:
        print(f"- {note}")
    print(f"Next: open it, remove anything private, then run: python qa_agent.py generate {path}")
    return path


def ask_user(folder, questions):
    """Ask in the terminal and write the replies to questions.md."""
    print("\nAnswer now, or press Enter to skip.")
    path = folder / "questions.md"
    text = path.read_text(encoding="utf-8")
    for q in questions:
        reply = input(f"\n{q['id']} ({q['about']}): {q['question']}\n> ").strip()
        if reply:
            start = text.index("\nAnswer:", text.index(f"## {q['id']} (")) + len("\nAnswer:")
            text = f"{text[:start]} {reply}{text[start:]}"
    path.write_text(text, encoding="utf-8")


def load_settings(path):
    """Read keys and settings from a .env file, if there is one. The file wins over the terminal."""
    from dotenv import dotenv_values
    if not path.exists():
        return
    # utf-8-sig, because some Windows editors add a BOM
    values = {k: v for k, v in dotenv_values(path, encoding="utf-8-sig", interpolate=False).items() if v}
    if "ANTHROPIC_BASE_URL" in values and "ANTHROPIC_API_KEY" not in values:
        # Otherwise a Claude key from the terminal could be sent to another company
        raise AgentError(f"{path.name} sets ANTHROPIC_BASE_URL, so it must set ANTHROPIC_API_KEY too.")
    if "ANTHROPIC_API_KEY" in values:
        os.environ.pop("ANTHROPIC_AUTH_TOKEN", None)
    os.environ.update(values)


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Turn a requirement into checked test cases.")
    parser.add_argument("--model", default=os.environ.get("QA_AGENT_MODEL"),
                        help="Claude model ID (or set QA_AGENT_MODEL)")
    parser.add_argument("--no-fallback", action="store_true",
                        default=os.environ.get("QA_AGENT_FALLBACK", "").lower() == "off",
                        help="for models that do not support server-side fallback (or set QA_AGENT_FALLBACK=off)")
    commands = parser.add_subparsers(dest="command", required=True)
    ticket = commands.add_parser("fetch", help="save a Jira ticket as a requirement file")
    ticket.add_argument("key", help="for example PROJ-123")
    ticket.add_argument("--field", action="append", default=[], metavar="NAME",
                        help="also read this field, for example \"Acceptance Criteria\". Can be repeated")
    ticket.add_argument("--out", type=Path, help="default: requirements/<key>.md")
    first = commands.add_parser("generate", help="create test cases and a list of questions")
    first.add_argument("requirement", type=Path)
    first.add_argument("--out", type=Path, help="default: runs/<requirement file name>")
    first.add_argument("--language", default="English")
    first.add_argument("--max-cases", type=int, default=25)
    first.add_argument("--ask", action="store_true", help="answer the open questions right away")
    second = commands.add_parser("resume", help="apply the answers written in questions.md")
    second.add_argument("folder", type=Path)
    args = parser.parse_args(argv)
    if args.command != "fetch" and not args.model:
        parser.error("choose a model with --model or QA_AGENT_MODEL, see README.md")
    return args


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        load_settings(Path(__file__).with_name(".env"))
    except (AgentError, OSError, UnicodeDecodeError) as error:
        print(f"Stopped: could not use .env: {error}", file=sys.stderr)
        return 1
    args = parse_args(argv)
    if args.command == "fetch":
        from jira import Jira, JiraError
        try:
            fetch(Jira.from_env(), args.key, args.out, args.field)
            return 0
        except (AgentError, JiraError, OSError) as error:
            print(f"Stopped: {error}", file=sys.stderr)
            return 1
    from llm import Claude, LLMError  # here, so the checks can be tested without the SDK
    llm = None
    try:
        llm = Claude(args.model, fallback=not args.no_fallback)
        if args.command == "generate":
            folder = args.out or Path("runs") / args.requirement.stem
            questions = generate(llm, args.requirement, folder, args.language, args.max_cases)
            if args.ask and questions:
                ask_user(folder, questions)
                resume(llm, folder)
            elif questions:
                print(f"Next: answer {folder / 'questions.md'}, then run: python qa_agent.py resume {folder}")
        else:
            resume(llm, args.folder)
        print("The format is checked, the content is not. Review every expected result.")
        return 0
    except (AgentError, LLMError, OSError) as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 1
    finally:
        if llm and llm.output_tokens:
            print(f"Tokens used: {llm.input_tokens} in, {llm.output_tokens} out")


if __name__ == "__main__":
    sys.exit(main())
