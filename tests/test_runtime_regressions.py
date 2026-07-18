import importlib
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def unload_modules(*names: str) -> None:
    for name in names:
        sys.modules.pop(name, None)


class FakeCompletions:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        message = SimpleNamespace(content="ok", tool_calls=None)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class FakeClient:
    def __init__(self) -> None:
        self.chat = SimpleNamespace(completions=FakeCompletions())


class DeepSeekDefaultsTest(unittest.TestCase):
    def tearDown(self) -> None:
        unload_modules("agent", "agent_with_file", "tools", "config")

    def test_config_defaults_match_documented_deepseek_values(self) -> None:
        with patch.dict(
            os.environ,
            {
                "DEEPSEEK_API_KEY": "test-key",
                "DEEPSEEK_BASE_URL": "",
                "DEEPSEEK_MODEL": "",
            },
            clear=True,
        ):
            unload_modules("config")
            config = importlib.import_module("config")

        self.assertEqual(config.DEEPSEEK_BASE_URL, "https://api.deepseek.com")
        self.assertEqual(config.DEEPSEEK_MODEL, "deepseek-chat")

    def test_tools_use_defaults_for_client_and_model_calls(self) -> None:
        with patch.dict(os.environ, {"DEEPSEEK_API_KEY": "test-key"}, clear=True):
            unload_modules("tools", "config")
            tools = importlib.import_module("tools")

        self.assertEqual(str(tools.client.base_url).rstrip("/"), "https://api.deepseek.com")

        fake_client = FakeClient()
        tools.client = fake_client

        self.assertEqual(tools.analyze_resume({"skills": []}), "ok")
        self.assertEqual(tools.match_jd({"skills": []}, "JD text"), "ok")

        calls = fake_client.chat.completions.calls
        self.assertEqual(calls[0]["model"], "deepseek-chat")
        self.assertEqual(calls[1]["model"], "deepseek-chat")

    def test_agent_loops_use_default_model(self) -> None:
        with patch.dict(os.environ, {"DEEPSEEK_API_KEY": "test-key"}, clear=True):
            unload_modules("agent", "agent_with_file", "tools", "config")
            agent = importlib.import_module("agent")
            agent_with_file = importlib.import_module("agent_with_file")

        for module in (agent, agent_with_file):
            fake_client = FakeClient()
            module.client = fake_client

            answer, tool_calls_log = module.chat_with_tools("请分析这份简历")

            self.assertEqual(answer, "ok")
            self.assertEqual(tool_calls_log, [])
            calls = fake_client.chat.completions.calls
            self.assertEqual(calls[0]["model"], "deepseek-chat")


class StreamlitToastCompatibilityTest(unittest.TestCase):
    def tearDown(self) -> None:
        unload_modules("app_streamlit")

    def test_show_upload_success_uses_legacy_toast_signature(self) -> None:
        fake_streamlit = SimpleNamespace(toast=Mock())

        with patch.dict(sys.modules, {"streamlit": fake_streamlit}):
            unload_modules("app_streamlit")
            app_streamlit = importlib.import_module("app_streamlit")
            app_streamlit.show_upload_success("uploaded")

        fake_streamlit.toast.assert_called_once_with("uploaded", icon="\u2705")


if __name__ == "__main__":
    unittest.main()
