import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

os.environ.setdefault("DEEPSEEK_API_KEY", "test-deepseek-key")
os.environ.setdefault("DEEPSEEK_MODEL", "deepseek-chat")

from main import ANALYZE_API_KEY_ENV, app, verify_analyze_api_key  # noqa: E402


class AnalyzeApiKeyTests(unittest.TestCase):
    def test_missing_config_fails_closed(self) -> None:
        with patch.dict(os.environ, {ANALYZE_API_KEY_ENV: ""}):
            with self.assertRaises(HTTPException) as raised:
                verify_analyze_api_key("anything")

        self.assertEqual(raised.exception.status_code, 503)

    def test_missing_or_wrong_header_is_rejected(self) -> None:
        with patch.dict(os.environ, {ANALYZE_API_KEY_ENV: "expected"}):
            for supplied in (None, "", "wrong"):
                with self.subTest(supplied=supplied):
                    with self.assertRaises(HTTPException) as raised:
                        verify_analyze_api_key(supplied)

                    self.assertEqual(raised.exception.status_code, 401)

    def test_matching_header_is_accepted(self) -> None:
        with patch.dict(os.environ, {ANALYZE_API_KEY_ENV: "expected"}):
            self.assertIsNone(verify_analyze_api_key("expected"))

    def test_analyze_route_rejects_missing_header_before_llm_call(self) -> None:
        client = TestClient(app)
        with patch.dict(os.environ, {ANALYZE_API_KEY_ENV: "expected"}):
            with patch("main.chat_with_tools") as chat_with_tools:
                response = client.post("/analyze", json={"resume_text": "resume"})

        self.assertEqual(response.status_code, 401)
        chat_with_tools.assert_not_called()

    def test_analyze_route_accepts_matching_header(self) -> None:
        client = TestClient(app)
        with patch.dict(os.environ, {ANALYZE_API_KEY_ENV: "expected"}):
            with patch(
                "main.chat_with_tools",
                return_value=("ok", ["extract_contact"]),
            ) as chat_with_tools:
                response = client.post(
                    "/analyze",
                    headers={"X-API-Key": "expected"},
                    json={"question": "分析", "resume_text": "resume", "jd_text": None},
                )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"answer": "ok", "tool_calls_log": ["extract_contact"]})
        chat_with_tools.assert_called_once()


if __name__ == "__main__":
    unittest.main()
