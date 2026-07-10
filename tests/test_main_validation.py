import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("DEEPSEEK_API_KEY", "test-key")
os.environ.setdefault("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
os.environ.setdefault("DEEPSEEK_MODEL", "deepseek-chat")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pydantic import ValidationError  # noqa: E402

from main import AnalyzeRequest, MAX_JD_TEXT_CHARS, MAX_RESUME_TEXT_CHARS  # noqa: E402


class AnalyzeRequestValidationTest(unittest.TestCase):
    def test_rejects_oversized_resume_text(self) -> None:
        with self.assertRaises(ValidationError):
            AnalyzeRequest(resume_text="x" * (MAX_RESUME_TEXT_CHARS + 1))

    def test_rejects_oversized_jd_text(self) -> None:
        with self.assertRaises(ValidationError):
            AnalyzeRequest(
                resume_text="valid resume",
                jd_text="x" * (MAX_JD_TEXT_CHARS + 1),
            )

    def test_accepts_typical_resume_and_jd_text(self) -> None:
        request = AnalyzeRequest(
            resume_text="valid resume",
            jd_text="valid jd",
        )

        self.assertEqual(request.resume_text, "valid resume")
        self.assertEqual(request.jd_text, "valid jd")


if __name__ == "__main__":
    unittest.main()
