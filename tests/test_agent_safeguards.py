import contextlib
import io
import json
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("DEEPSEEK_API_KEY", "test-key")
os.environ.setdefault("DEEPSEEK_BASE_URL", "https://example.com")
os.environ.setdefault("DEEPSEEK_MODEL", "test-model")

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

import agent_with_file  # noqa: E402
from agent_runtime import ToolLoopLimitExceeded  # noqa: E402


class FakeCompletions:
    def __init__(self, messages):
        self.messages = list(messages)

    def create(self, **kwargs):
        if not self.messages:
            raise AssertionError("fake completion client was called too many times")
        return SimpleNamespace(choices=[SimpleNamespace(message=self.messages.pop(0))])


def make_fake_client(*messages):
    return SimpleNamespace(
        chat=SimpleNamespace(completions=FakeCompletions(messages)),
    )


def make_tool_message(name, arguments):
    call = SimpleNamespace(
        id="call-1",
        function=SimpleNamespace(name=name, arguments=json.dumps(arguments)),
    )
    return SimpleNamespace(tool_calls=[call], content=None)


def make_final_message(content):
    return SimpleNamespace(tool_calls=[], content=content)


class AgentSafeguardsTest(unittest.TestCase):
    def patch_client(self, fake_client):
        original_client = agent_with_file.client
        agent_with_file.client = fake_client
        self.addCleanup(setattr, agent_with_file, "client", original_client)

    def test_tool_result_log_hides_resume_pii_by_default(self):
        self.patch_client(
            make_fake_client(
                make_tool_message("extract_contact", {"text": "ignored"}),
                make_final_message("done"),
            )
        )
        resume_text = "姓名 Alice\n手机 13800000000\n邮箱 alice@example.com"

        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            answer, tool_calls_log = agent_with_file.chat_with_tools(
                "请分析这份简历",
                resume_text=resume_text,
            )

        self.assertEqual(answer, "done")
        self.assertEqual(tool_calls_log, ["extract_contact"])
        output = stdout.getvalue()
        self.assertIn("[工具结果] extract_contact: <hidden>", output)
        self.assertNotIn("13800000000", output)
        self.assertNotIn("alice@example.com", output)

    def test_tool_round_limit_stops_repeated_tool_calls(self):
        self.patch_client(
            make_fake_client(
                make_tool_message("extract_contact", {"text": "ignored"}),
                make_tool_message("extract_contact", {"text": "ignored"}),
            )
        )

        with self.assertRaises(ToolLoopLimitExceeded):
            agent_with_file.chat_with_tools(
                "请分析这份简历",
                resume_text="手机 13800000000",
                max_tool_rounds=1,
            )


if __name__ == "__main__":
    unittest.main()
