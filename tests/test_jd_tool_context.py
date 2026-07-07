import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("DEEPSEEK_API_KEY", "test-key")
os.environ.setdefault("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
os.environ.setdefault("DEEPSEEK_MODEL", "deepseek-chat")

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

import agent_with_file  # noqa: E402
import main  # noqa: E402


def make_response(message):
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class JdToolContextTests(unittest.TestCase):
    def test_chat_with_tools_uses_request_jd_when_tool_args_omit_it(self):
        calls = []
        tool_call = SimpleNamespace(
            id="tool-call-1",
            function=SimpleNamespace(
                name="match_jd",
                arguments='{"data": {"skills": ["Python"]}}',
            ),
        )
        first_message = SimpleNamespace(tool_calls=[tool_call], content=None)
        final_message = SimpleNamespace(tool_calls=None, content="done")
        responses = [make_response(first_message), make_response(final_message)]

        def fake_create(**kwargs):
            calls.append(kwargs)
            return responses.pop(0)

        fake_client = SimpleNamespace(
            chat=SimpleNamespace(completions=SimpleNamespace(create=fake_create))
        )
        seen = {}

        def fake_match_jd(data, jd_text):
            seen["data"] = data
            seen["jd_text"] = jd_text
            return "matched"

        with patch.object(agent_with_file, "client", fake_client), patch.object(
            agent_with_file, "match_jd", fake_match_jd
        ):
            answer, tool_calls_log = agent_with_file.chat_with_tools(
                "请匹配岗位",
                resume_text="resume text",
                jd_text="full jd from request",
            )

        self.assertEqual(answer, "done")
        self.assertEqual(tool_calls_log, ["match_jd"])
        self.assertEqual(seen["data"], {"skills": ["Python"]})
        self.assertEqual(seen["jd_text"], "full jd from request")
        self.assertEqual(len(calls), 2)

    def test_analyze_passes_request_jd_to_agent(self):
        captured = {}

        def fake_chat_with_tools(user_input, resume_text=None, jd_text=None):
            captured["user_input"] = user_input
            captured["resume_text"] = resume_text
            captured["jd_text"] = jd_text
            return "answer", ["match_jd"]

        request = main.AnalyzeRequest(
            question="请匹配岗位",
            resume_text="resume body",
            jd_text="jd body",
        )

        with patch.object(main, "chat_with_tools", fake_chat_with_tools):
            response = main.analyze(request)

        self.assertEqual(response.answer, "answer")
        self.assertEqual(response.tool_calls_log, ["match_jd"])
        self.assertIn("【岗位 JD】\njd body", captured["user_input"])
        self.assertEqual(captured["resume_text"], "resume body")
        self.assertEqual(captured["jd_text"], "jd body")


if __name__ == "__main__":
    unittest.main()
