import sys
import types
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

dotenv = types.ModuleType("dotenv")
dotenv.load_dotenv = lambda *args, **kwargs: None
sys.modules.setdefault("dotenv", dotenv)

openai = types.ModuleType("openai")


class OpenAI:
    def __init__(self, *args, **kwargs):
        pass


openai.OpenAI = OpenAI
sys.modules.setdefault("openai", openai)

from tools import extract_experience  # noqa: E402


class ExtractExperienceTests(unittest.TestCase):
    def test_extracts_sample_resume_sections(self):
        text = (PROJECT_ROOT / "samples" / "resume_sample.txt").read_text(encoding="utf-8")

        result = extract_experience(text)

        self.assertEqual(len(result["项目经历"]), 2)
        self.assertEqual(len(result["实习经历"]), 2)
        self.assertEqual(
            result["自我评价"],
            ["学习能力强，对 AI Agent 方向有浓厚兴趣，乐于动手实践。"],
        )


if __name__ == "__main__":
    unittest.main()
