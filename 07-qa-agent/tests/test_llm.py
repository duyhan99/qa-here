"""Runs the real SDK against a fake API on this computer. No API key needed."""
import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import anthropic

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from llm import Claude, LLMError  # noqa: E402


class FakeAPI(BaseHTTPRequestHandler):
    stop_reason, status, request = "end_turn", 200, None

    def log_message(self, *args):
        pass

    def do_POST(self):
        cls = type(self)
        cls.request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        cls.beta = self.headers.get("anthropic-beta")
        if cls.status != 200:
            body = json.dumps({"type": "error", "error": {"type": "x", "message": "nope"}})
        else:
            message = {"id": "m", "type": "message", "role": "assistant", "model": "test-model",
                       "content": [], "stop_reason": None, "stop_sequence": None,
                       "usage": {"input_tokens": 5, "output_tokens": 1}}
            events = [
                {"type": "message_start", "message": message},
                {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
                {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "Xin "}},
                {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "chào"}},
                {"type": "content_block_stop", "index": 0},
                {"type": "message_delta", "delta": {"stop_reason": cls.stop_reason, "stop_sequence": None},
                 "usage": {"output_tokens": 7}},
                {"type": "message_stop"},
            ]
            body = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events)
        data = body.encode()
        self.send_response(cls.status)
        self.send_header("Content-Type", "text/event-stream" if cls.status == 200 else "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class ClaudeTest(unittest.TestCase):
    def setUp(self):
        FakeAPI.stop_reason, FakeAPI.status = "end_turn", 200
        server = HTTPServer(("127.0.0.1", 0), FakeAPI)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.client = anthropic.Anthropic(
            api_key="test", base_url=f"http://127.0.0.1:{server.server_port}", max_retries=0)

    def ask(self, **options):
        llm = Claude("test-model", client=self.client, **options)
        return llm, llm.ask([{"role": "user", "content": "hi"}])

    def test_streams_text_and_counts_tokens(self):
        llm, (content, text) = self.ask()
        self.assertEqual(text, "Xin chào")
        self.assertEqual((llm.input_tokens, llm.output_tokens), (5, 7))
        self.assertEqual(FakeAPI.request["model"], "test-model")
        self.assertEqual(FakeAPI.request["fallbacks"], "default")
        self.assertIn("server-side-fallback", FakeAPI.beta)
        # The answer must be accepted as history in the next request
        llm.ask([{"role": "user", "content": "hi"}, {"role": "assistant", "content": content},
                 {"role": "user", "content": "again"}])
        self.assertEqual(FakeAPI.request["messages"][1]["content"][0]["text"], "Xin chào")

    def test_without_fallback(self):
        self.ask(fallback=False)
        self.assertNotIn("fallbacks", FakeAPI.request)

    def test_incomplete_answers_are_errors(self):
        for reason, message in (("max_tokens", "cut off"), ("refusal", "declined"), ("tool_use", "Unexpected")):
            with self.subTest(reason):
                FakeAPI.stop_reason = reason
                with self.assertRaisesRegex(LLMError, message):
                    self.ask()

    def test_missing_key_is_readable(self):
        self.client.api_key = None
        FakeAPI.request = None
        with self.assertRaisesRegex(LLMError, "No API key"):
            self.ask()
        self.assertIsNone(FakeAPI.request)

    def test_api_errors_are_readable(self):
        for status, message in ((401, "credentials"), (404, "not found"), (429, "Rate limit"), (500, "500")):
            with self.subTest(status):
                FakeAPI.status = status
                with self.assertRaisesRegex(LLMError, message):
                    self.ask()


if __name__ == "__main__":
    unittest.main()
