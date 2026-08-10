import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException
from fastapi.testclient import TestClient


SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def fresh_import(module_name: str):
    for name in ("main", "agent_with_file", "agent", "tools", "config", "app_streamlit"):
        sys.modules.pop(name, None)
    return __import__(module_name)


class RuntimeHardeningTests(unittest.TestCase):
    def test_health_imports_without_deepseek_api_key(self):
        with patch.dict(os.environ, {"DEEPSEEK_API_KEY": ""}, clear=False):
            main = fresh_import("main")

        self.assertEqual(main.health(), {"status": "ok"})

    def test_analyze_returns_controlled_error_without_deepseek_api_key(self):
        with patch.dict(os.environ, {"DEEPSEEK_API_KEY": ""}, clear=False):
            main = fresh_import("main")
            req = main.AnalyzeRequest(resume_text="简历内容")

            with self.assertRaises(HTTPException) as ctx:
                main.analyze(req)

        self.assertEqual(ctx.exception.status_code, 503)
        self.assertIn("DEEPSEEK_API_KEY", ctx.exception.detail)

    def test_cors_does_not_allow_credentials_for_wildcard_origin(self):
        main = fresh_import("main")
        client = TestClient(main.app)

        response = client.options(
            "/analyze",
            headers={
                "Origin": "https://evil.example",
                "Access-Control-Request-Method": "POST",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("access-control-allow-credentials", response.headers)

    def test_empty_llm_choices_raise_controlled_runtime_error(self):
        agent_with_file = fresh_import("agent_with_file")

        class FakeCompletions:
            def create(self, **_kwargs):
                return SimpleNamespace(choices=[])

        fake_client = SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions()))
        agent_with_file.get_client = lambda: fake_client

        with self.assertRaisesRegex(RuntimeError, "未返回有效结果"):
            agent_with_file.chat_with_tools("请分析简历", resume_text="简历内容")

    def test_streamlit_api_timeout_is_configurable_and_safe(self):
        with patch.dict(os.environ, {"API_TIMEOUT_SECONDS": "450"}, clear=False):
            app_streamlit = fresh_import("app_streamlit")
        self.assertEqual(app_streamlit.API_TIMEOUT_SECONDS, 450.0)

        with patch.dict(os.environ, {"API_TIMEOUT_SECONDS": "not-a-number"}, clear=False):
            app_streamlit = fresh_import("app_streamlit")
        self.assertEqual(app_streamlit.API_TIMEOUT_SECONDS, 300.0)


if __name__ == "__main__":
    unittest.main()
