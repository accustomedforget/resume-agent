import sys
import types
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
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

from tools import extract_skills  # noqa: E402


class ExtractSkillsTests(unittest.TestCase):
    def test_preserves_dotted_technology_names(self):
        text = (
            "技能\n"
            "Python、Node.js、Vue.js、Docker\n"
            "项目经历\n"
            "1. CRM 系统\n"
        )

        self.assertEqual(
            extract_skills(text),
            {"skills": ["Python", "Node.js", "Vue.js", "Docker"]},
        )

    def test_extracts_inline_colon_skills_header(self):
        text = (
            "个人简介\n"
            "技能：Python、Java、Git\n"
            "项目经历\n"
            "1. DeepSeek Agent\n"
        )

        self.assertEqual(
            extract_skills(text),
            {"skills": ["Python", "Java", "Git"]},
        )


if __name__ == "__main__":
    unittest.main()
