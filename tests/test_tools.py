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

    def test_extracts_work_experience_aliases(self):
        text = """张三
手机：13812345678

工作经历
1. 甲公司后端工程师
   - 负责核心接口
10. 乙公司平台负责人
   - 负责 Agent 平台

自我评价
执行力强
"""

        result = extract_experience(text)

        self.assertEqual(result["项目经历"], [])
        self.assertEqual(
            result["实习经历"],
            [
                "甲公司后端工程师\n   - 负责核心接口",
                "乙公司平台负责人\n   - 负责 Agent 平台",
            ],
        )
        self.assertEqual(result["自我评价"], ["执行力强"])

    def test_stops_work_experience_at_next_resume_section(self):
        text = """李四

项目经验
1. 推荐系统

工作经验
1. 搜索服务

教育背景
某某大学 软件工程
"""

        result = extract_experience(text)

        self.assertEqual(result["项目经历"], ["推荐系统"])
        self.assertEqual(result["实习经历"], ["搜索服务"])
        self.assertEqual(result["自我评价"], [])


if __name__ == "__main__":
    unittest.main()
