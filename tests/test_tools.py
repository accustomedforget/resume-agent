import os
import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

os.environ.setdefault("DEEPSEEK_API_KEY", "test-key")
os.environ.setdefault("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
os.environ.setdefault("DEEPSEEK_MODEL", "deepseek-chat")

from tools import extract_skills  # noqa: E402


class ExtractSkillsTest(unittest.TestCase):
    def test_section_keyword_inside_skill_text_is_preserved(self):
        text = (
            "技能\n"
            "Python、项目经历管理、Git\n"
            "项目经历\n"
            "1. CRM 系统\n"
            "实习经历\n"
            "1. 后端实习\n"
            "自我评价\n"
            "认真负责\n"
        )

        self.assertEqual(
            extract_skills(text),
            {"skills": ["Python", "项目经历管理", "Git"]},
        )

    def test_skills_stop_at_standalone_next_heading(self):
        text = (
            "技能\n"
            "Python、Git\n"
            "项目经历\n"
            "1. CRM 系统\n"
        )

        self.assertEqual(extract_skills(text), {"skills": ["Python", "Git"]})


if __name__ == "__main__":
    unittest.main()
