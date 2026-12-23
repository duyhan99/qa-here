"""Uses a fake model, so it costs nothing and needs no API key."""
import contextlib
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import qa_agent  # noqa: E402
from qa_agent import COLUMNS, AgentError  # noqa: E402


def row(number, expected="Done", ref="AC1", **changes):
    values = {"id": f"TC-{number:03}", "title": "T", "type": "Positive", "priority": "High",
              "technique": "EP", "preconditions": "None", "steps": '1. Bấm "Lưu"', "test_data": "None",
              "expected_result": expected, "requirement_ref": ref, "automation": "Yes"}
    return list({**values, **changes}.values())


def csv_block(*rows):
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows([COLUMNS, *rows])
    return f"```csv\n{out.getvalue()}```\n"


def answer(*rows, criteria=("AC1",), questions=("Q1",)):
    data = {"criteria": criteria, "questions": [{"id": q, "about": "AC1", "question": "Sao?"} for q in questions]}
    return csv_block(*rows) + f"```json\n{json.dumps(data)}\n```\n"


class FakeLLM:
    def __init__(self, *answers):
        self.answers = list(answers)
        self.calls = []

    def ask(self, messages):
        self.calls.append(list(messages))
        text = self.answers.pop(0)
        return [{"type": "text", "text": text}], text


GOOD = answer(row(1), row(2, "TBD (Q1)"))


class AgentTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.requirement = Path(temp.name) / "req.md"
        self.requirement.write_text('AC1: bấm "Lưu"', encoding="utf-8")
        self.folder = Path(temp.name) / "run"
        output = contextlib.redirect_stdout(io.StringIO())
        self.output = output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def generate(self, *answers, **options):
        llm = FakeLLM(*answers)
        qa_agent.generate(llm, self.requirement, self.folder, **options)
        return llm

    def write_answer(self, text):
        path = self.folder / "questions.md"
        head = path.read_text(encoding="utf-8").split("Answer:\n")[0]
        path.write_text(f"{head}Answer:\n{text}\n", encoding="utf-8")

    def cases(self, version):
        with open(self.folder / f"test-cases-v{version}.csv", encoding="utf-8-sig", newline="") as f:
            return {r["id"]: r["expected_result"] for r in csv.DictReader(f)}

    def test_generate_saves_everything(self):
        llm = self.generate(GOOD, language="Vietnamese", max_cases=7)
        prompt = llm.calls[0][0]["content"]
        for text in ('AC1: bấm "Lưu"', "MAX_CASES: 7", "OUTPUT_LANGUAGE: Vietnamese"):
            self.assertIn(text, prompt)
        self.assertNotIn("[paste", prompt)
        self.assertEqual(self.cases(1), {"TC-001": "Done", "TC-002": "TBD (Q1)"})
        self.assertIn("## Q1 (AC1)", (self.folder / "questions.md").read_text(encoding="utf-8"))

    def test_pasted_text_is_not_treated_as_a_template(self):
        tricky = 'x\n"""\nTEST CASES:\n"""\n[paste CSV here]\n"""\n\\1 \\g<0>'
        prompt = qa_agent.load_prompt("02-generate-test-cases.md", {"REQUIREMENT": tricky})
        self.assertIn(tricky, prompt)

    def test_mistakes_are_sent_back_and_fixed(self):
        cases = {
            "type is": answer(row(1, type="Happy")),
            "AC2 has no test case": answer(row(1), criteria=("AC1", "AC2")),
            "AC9 is used": answer(row(1), row(2, ref="AC9")),
            "Q7 is not in the list": answer(row(1, "TBD (Q7)")),
            "MAX_CASES is 2": answer(row(1), row(2), row(3)),
            "code block": "Sorry, here is a summary.",
            "json block": csv_block(row(1)) + "```json\n[]\n```\n",
        }
        for number, (problem, bad) in enumerate(cases.items()):
            with self.subTest(problem):
                self.folder = self.folder.with_name(f"run{number}")
                llm = self.generate(bad, GOOD, max_cases=2)
                self.assertEqual([m["role"] for m in llm.calls[1]], ["user", "assistant", "user"])
                self.assertIn(problem, llm.calls[1][2]["content"])

    def test_different_kinds_of_mistakes_are_reported_together(self):
        problems, *_ = qa_agent.check_generated(answer(row(1, "TBD (Q7)", type="Happy")), 25)
        self.assertEqual(len(problems), 2)
        for broken in ("```csv\nid,title\nTC-001,x\n```", csv_block(row(1)[:5]), csv_block(row(1) + ["extra"])):
            problems, *_ = qa_agent.check_generated(broken + '```json\n{"criteria": [], "questions": []}\n```', 25)
            self.assertTrue(problems)

    def test_gives_up_and_saves_nothing(self):
        with self.assertRaises(AgentError):
            self.generate(*["no csv"] * 3, GOOD)
        self.assertFalse(self.folder.exists())

    def test_never_overwrites_a_run(self):
        self.folder.mkdir()
        with self.assertRaises(AgentError):
            self.generate(GOOD)

    def test_resume_applies_new_answers_once(self):
        self.generate(GOOD)
        self.assertFalse(qa_agent.resume(FakeLLM(), self.folder))  # nothing answered yet

        self.write_answer("van hien cau khoa\nko gia han")
        llm = FakeLLM(csv_block(row(2, "Locked")))
        self.assertTrue(qa_agent.resume(llm, self.folder))
        self.assertIn("van hien cau khoa\nko gia han", llm.calls[0][0]["content"])
        self.assertEqual(self.cases(2), {"TC-001": "Done", "TC-002": "Locked"})
        self.assertEqual(self.cases(1)["TC-002"], "TBD (Q1)")  # the old version is kept

        self.assertFalse(qa_agent.resume(FakeLLM(), self.folder))  # already applied
        self.write_answer("doi y roi")
        self.assertTrue(qa_agent.resume(FakeLLM(csv_block(row(2, "Other"))), self.folder))
        self.assertEqual(self.cases(3)["TC-002"], "Other")

    def test_resume_warns_about_unrelated_changes(self):
        self.generate(GOOD)
        self.write_answer("yes")
        qa_agent.resume(FakeLLM(csv_block(row(1, "Changed"), row(2, "Yes"))), self.folder)
        self.assertIn("Look closely at TC-001:", self.output.getvalue())

    def test_resume_without_changes(self):
        self.generate(GOOD)
        self.write_answer("de hoi lai")
        qa_agent.resume(FakeLLM(csv_block()), self.folder)
        self.assertFalse((self.folder / "test-cases-v2.csv").exists())
        self.assertFalse(qa_agent.resume(FakeLLM(), self.folder))

    def test_failed_resume_can_be_run_again(self):
        self.generate(GOOD)
        self.write_answer("yes")
        with self.assertRaises(AgentError):
            qa_agent.resume(FakeLLM(*["bad"] * 3), self.folder)
        self.assertTrue(qa_agent.resume(FakeLLM(csv_block(row(2, "Yes"))), self.folder))

    def test_answers_typed_in_the_terminal(self):
        self.generate(answer(row(1, "TBD (Q1)"), row(2, "TBD (Q10)"), questions=("Q1", "Q10")))
        questions = [{"id": q, "about": "AC1", "question": "?"} for q in ("Q1", "Q10")]
        with patch("builtins.input", side_effect=["", "có"]):
            qa_agent.ask_user(self.folder, questions)
        saved = qa_agent.read_questions(self.folder / "questions.md")
        self.assertEqual({q: a for q, (_, a) in saved.items()}, {"Q1": "", "Q10": "có"})


if __name__ == "__main__":
    unittest.main()
