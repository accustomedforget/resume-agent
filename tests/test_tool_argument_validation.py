import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("DEEPSEEK_API_KEY", "test-key")
os.environ.setdefault("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
os.environ.setdefault("DEEPSEEK_MODEL", "deepseek-chat")

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

import agent  # noqa: E402
import agent_with_file  # noqa: E402


class ToolArgumentValidationTests(unittest.TestCase):
    def test_extract_tool_uses_canonical_resume_text_when_arguments_are_malformed(self):
        result = agent_with_file.run_tool(
            "extract_contact",
            "{not valid json",
            resume_text="姓名 Alice\n手机 13800000000\n邮箱 alice@example.com",
        )

        self.assertIn("13800000000", result)
        self.assertIn("alice@example.com", result)

    def test_malformed_json_returns_tool_error_instead_of_raising(self):
        result = agent_with_file.run_tool("analyze_resume", "{not valid json")

        self.assertIn("工具参数 JSON 无效", result)

    def test_non_object_json_returns_tool_error_instead_of_raising(self):
        result = agent.run_tool("extract_contact", "null")

        self.assertIn("工具参数必须是 JSON 对象", result)

    def test_missing_required_argument_returns_tool_error_instead_of_raising(self):
        result = agent_with_file.run_tool("match_jd", '{"data": {}}')

        self.assertIn("缺少工具参数: jd_text", result)

    def test_wrong_argument_type_returns_tool_error_instead_of_raising(self):
        result = agent.run_tool("extract_skills", '{"text": ["not", "a", "string"]}')

        self.assertIn("工具参数 text 类型错误", result)


if __name__ == "__main__":
    unittest.main()
