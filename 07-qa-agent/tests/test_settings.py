import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

FOLDER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FOLDER))
import qa_agent  # noqa: E402


class SettingsTest(unittest.TestCase):
    def load(self, text, terminal=None, encoding="utf-8"):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, terminal or {}, clear=True):
            path = Path(folder) / ".env"
            path.write_text(text, encoding=encoding)
            qa_agent.load_settings(path)
            return dict(os.environ)

    def test_file_wins_and_empty_values_are_ignored(self):
        loaded = self.load("QA_AGENT_MODEL=new\nANTHROPIC_API_KEY=\n# JIRA_SITE=x\n",
                           {"QA_AGENT_MODEL": "old", "ANTHROPIC_API_KEY": "kept"})
        self.assertEqual(loaded, {"QA_AGENT_MODEL": "new", "ANTHROPIC_API_KEY": "kept"})

    def test_windows_file_and_special_characters(self):
        loaded = self.load("JIRA_API_TOKEN=a=b#c${HOME}$d\r\nJIRA_EMAIL = me@example.com\r\n", encoding="utf-8-sig")
        self.assertEqual(loaded, {"JIRA_API_TOKEN": "a=b#c${HOME}$d", "JIRA_EMAIL": "me@example.com"})

    def test_a_claude_key_is_not_sent_elsewhere(self):
        with self.assertRaises(qa_agent.AgentError):
            self.load("ANTHROPIC_BASE_URL=https://other.example\n", {"ANTHROPIC_API_KEY": "claude"})
        loaded = self.load("ANTHROPIC_BASE_URL=https://other.example\nANTHROPIC_API_KEY=other\n",
                           {"ANTHROPIC_AUTH_TOKEN": "claude"})
        self.assertNotIn("ANTHROPIC_AUTH_TOKEN", loaded)

    def test_missing_file_is_fine(self):
        qa_agent.load_settings(Path("no-such-folder") / ".env")

    def test_fallback_setting(self):
        for value, expected in (("off", True), ("", False), ("on", False)):
            with self.subTest(value), patch.dict(os.environ, {"QA_AGENT_FALLBACK": value}):
                args = qa_agent.parse_args(["--model", "m", "resume", "x"])
                self.assertEqual(args.no_fallback, expected)

    def test_only_the_example_belongs_in_git(self):
        def ignored(name):
            return subprocess.run(["git", "check-ignore", "-q", "--no-index", name], cwd=FOLDER).returncode == 0
        if not (FOLDER.parent / ".git").exists():
            self.skipTest("not a git checkout")
        self.assertTrue(ignored(".env"))
        self.assertTrue(ignored(".env.local"))
        self.assertFalse(ignored(".env.example"))

    def test_example_has_no_values(self):
        loaded = self.load((FOLDER / ".env.example").read_text(encoding="utf-8"))
        self.assertEqual(loaded, {})


if __name__ == "__main__":
    unittest.main()
