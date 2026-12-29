"""Uses a fake Jira on this computer. No account needed."""
import base64
import contextlib
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import qa_agent  # noqa: E402
from jira import Jira, JiraError, blocks, ticket_markdown  # noqa: E402


def text(value, *marks):
    return {"type": "text", "text": value, "marks": [m if isinstance(m, dict) else {"type": m} for m in marks]}


def node(kind, *content, **attrs):
    return {"type": kind, "content": list(content), "attrs": attrs}


def p(*content):
    return node("paragraph", *[text(c) if isinstance(c, str) else c for c in content])


ISSUE = {
    "key": "SHOP-7",
    "names": {"summary": "Summary", "customfield_1": "Acceptance Criteria", "customfield_2": "Acceptance Criteria",
              "customfield_3": "Risk", "customfield_4": "Notes"},
    "fields": {
        "summary": "Đăng nhập", "issuetype": {"name": "Story"},
        "description": node("doc", p('Bấm "Đăng nhập"')),
        "customfield_1": None, "customfield_2": node("doc", node("orderedList", node("listItem", p("Khóa 15 phút")))),
        "customfield_3": {"value": "High"}, "customfield_4": None,
        "comment": {"comments": [{"body": node("doc", p("SECRET COMMENT"))}]},
        "attachment": [{"filename": "ui.png"}], "subtasks": [{"key": "SHOP-8"}],
    },
}


class FakeJira(BaseHTTPRequestHandler):
    scoped, status = False, 200

    def log_message(self, *args):
        pass

    def do_GET(self):
        cls = type(self)
        cls.paths.append(self.path)
        login = "Basic " + base64.b64encode(b"me@example.com:token").decode()
        status, body = 404, {}
        if self.path == "/_edge/tenant_info":
            status, body = 200, {"cloudId": "cloud-1"}
        elif self.path.startswith("/ex/jira/cloud-1/rest/api/3/issue/SHOP-7?" if cls.scoped
                                  else "/rest/api/3/issue/SHOP-7?") and self.headers["Authorization"] == login:
            status, body = cls.status, ISSUE
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class JiraTest(unittest.TestCase):
    def setUp(self):
        FakeJira.scoped, FakeJira.status, FakeJira.paths = False, 200, []
        server = HTTPServer(("127.0.0.1", 0), FakeJira)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.url = f"http://127.0.0.1:{server.server_port}"
        self.jira = Jira(self.url, "me@example.com", "token", gateway=self.url)

    def test_saves_a_file_to_check(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as output:
            path = Path(folder) / "new" / "r.md"
            qa_agent.fetch(self.jira, "shop-7", path, ["acceptance criteria", "Risk", "Notes"])
            saved = path.read_text(encoding="utf-8")
            with self.assertRaises(qa_agent.AgentError):
                qa_agent.fetch(self.jira, "SHOP-7", path)
        self.assertEqual(saved, '# SHOP-7: Đăng nhập\n\nType: Story\n\n## Description\n\nBấm "Đăng nhập"\n\n'
                                "## Acceptance Criteria\n\n1. Khóa 15 phút\n\n## Risk\n\nHigh\n")
        for note in ("Notes is empty", "ui.png", "SHOP-8"):
            self.assertIn(note, output.getvalue())
        self.assertNotIn("SECRET", saved + output.getvalue())

    def test_comments_are_not_requested_by_default(self):
        self.jira.issue("SHOP-7")
        self.assertNotIn("all", FakeJira.paths[0])
        self.assertNotIn("comment", FakeJira.paths[0])

    def test_token_with_scopes_uses_the_gateway(self):
        FakeJira.scoped = True
        self.assertEqual(self.jira.issue("SHOP-7")["key"], "SHOP-7")

    def test_unknown_field_lists_the_filled_ones(self):
        with self.assertRaisesRegex(JiraError, "Custom fields with a value: Acceptance Criteria, Risk$"):
            ticket_markdown(ISSUE, ["AC"])

    def test_errors_are_readable(self):
        with self.assertRaisesRegex(JiraError, "not found"):
            self.jira.issue("SHOP-9")
        for status, message in ((429, "limiting"), (500, "status 500"), (302, "status 302")):
            FakeJira.status = status
            with self.subTest(status), self.assertRaisesRegex(JiraError, message):
                self.jira.issue("SHOP-7")

    def test_bad_key_is_never_sent(self):
        for key in ("SHOP", "SHOP-7/../../myself", "SHOP-7?x=1"):
            with self.subTest(key), self.assertRaises(qa_agent.AgentError):
                qa_agent.fetch(self.jira, key, Path("unused.md"))
        self.assertEqual(FakeJira.paths, [])

    def test_settings_are_checked(self):
        good = {"JIRA_SITE": "https://me.atlassian.net/", "JIRA_EMAIL": "me@example.com", "JIRA_API_TOKEN": "x"}
        with patch.dict(os.environ, good):
            self.assertEqual(Jira.from_env().site, "https://me.atlassian.net")
            for site in ("http://me.atlassian.net", "https://me.atlassian.net.evil.com", "https://evil.com/.atlassian.net"):
                with self.subTest(site), patch.dict(os.environ, {"JIRA_SITE": site}), self.assertRaises(JiraError):
                    Jira.from_env()
            with patch.dict(os.environ, {"JIRA_API_TOKEN": ""}), self.assertRaisesRegex(JiraError, "JIRA_API_TOKEN"):
                Jira.from_env()


class MarkdownTest(unittest.TestCase):
    def check(self, expected, *nodes):
        self.assertEqual(blocks(nodes), expected)

    def test_text(self):
        self.check("a ~~old~~ here (http://x) http://y\nb",
                   p("a ", text("old", "strike"), " ", text("here", {"type": "link", "attrs": {"href": "http://x"}}),
                     " ", text("http://y", {"type": "link", "attrs": {"href": "http://y"}}),
                     {"type": "hardBreak"}, "b"))
        self.check("@An DONE 2026-01-02", p(node("mention", text="@An"), " ", node("status", text="DONE"), " ",
                                            node("date", timestamp="1767312000000")))

    def test_blocks(self):
        self.check("### Title\n\n> quote\n\n---\n\n```\n{}\n```", node("heading", text("Title"), level=1),
                   node("blockquote", p("quote")), node("rule"), node("codeBlock", text("{}")))
        self.check("- a\n  1. b\n- c", node("bulletList", node("listItem", p("a"), node("orderedList", node("listItem", p("b")))),
                                            node("listItem", p("c"))))
        self.check("- [x] a\n- [ ] b", node("taskList", node("taskItem", text("a"), state="DONE"),
                                            node("taskItem", text("b"), state="TODO")))
        self.check("| A | B |\n|---|---|\n| 1 / 2 | x\\|y |", node("table",
                   node("tableRow", node("tableHeader", p("A")), node("tableHeader", p("B"))),
                   node("tableRow", node("tableCell", p("1"), p("2")), node("tableCell", p("x|y")))))
        self.check("More\n\nin panel", node("expand", node("panel", p("in panel")), title="More"))

    def test_nothing_disappears_silently(self):
        self.check("[image or file not included]", node("mediaSingle", node("media", type="file")))
        self.check("[extension not included]", node("extension"))
        self.check("[newThing not included]", node("newThing"))
        self.check("kept", node("newContainer", p("kept")))
        self.check("a [newInline not included]", p("a ", node("newInline")))


if __name__ == "__main__":
    unittest.main()
