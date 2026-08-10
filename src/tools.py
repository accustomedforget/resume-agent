"""
简历分析工具定义

Day 1 目标：完成 extract_contact（正则提取联系方式）
后续：extract_skills、analyze_resume、match_jd
"""

import re
import os
import json

import config  # 触发 load_dotenv
from openai import OpenAI


_client: OpenAI | None = None
_client_config: tuple[str, str | None] | None = None


def get_client() -> OpenAI:
    """Create the DeepSeek client only when an LLM call actually needs it."""
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("DeepSeek API 未配置：缺少 DEEPSEEK_API_KEY")

    base_url = os.getenv("DEEPSEEK_BASE_URL")
    config_key = (api_key, base_url)

    global _client, _client_config
    if _client is None or _client_config != config_key:
        _client = OpenAI(
            api_key=api_key,
            base_url=base_url,
        )
        _client_config = config_key

    return _client


def extract_contact(text: str) -> dict:
    """
    从简历文本中提取联系方式。

    返回:
        {"phone": "...", "email": "...", "github": "..."}
        找不到的字段返回空字符串 ""
    """
    # TODO 1: 用正则提取手机号（11 位，1 开头）
    phone_match=re.search(r'1\d{10}',text)
    phone = phone_match.group() if phone_match else "" # 替换这里

    # TODO 2: 用正则提取邮箱
    email_match=re.search(r'[\w.+-]+@[\w.+]+\.[a-zA-Z]{2,}',text)
    email = email_match.group() if email_match else "" # 替换这里

    # TODO 3: 用正则提取 GitHub 链接（可选，找不到返回 ""）
    github_match=re.search(r'https?://(github\.com)/[\w.+-]+([\w.+-]+)?',text)
    github = github_match.group() if github_match else "" # 替换这里

    return {
        "phone": phone,
        "email": email,
        "github": github,
    }

Extract_contact_tool={
    "type":"function",
    "function":{
        "name":"extract_contact",
        "description":"提取简历上的联系方式：电话、邮箱、github链接",
        "parameters":{
            "type":"object",
            "properties": {
                "text": {"type": "string", "description": "简历文本"},
            },
            "required": ["text"],

        },
    },
}

# TODO 4（后续）: extract_skills、analyze_resume、match_jd 及对应 schema
def extract_skills(text:str)->dict:
    """

    从简历里面提取技能
    返回{"python","Git"}

    """
    # 思路，先提取技能段落，再根据符号去拆分技能
    block=re.search(r"技能\s*\n(.*?)(?=项目经历|实习经历|自我评价)",text,re.DOTALL)
    if not block:
        return {"skills":[]}
    
    raw=block.group(1)
    parts=re.split(r'[.、，：·\n|]',raw)

    skills = [p.strip() for p in parts if p.strip()]

    return{
        "skills":skills,
    }

Extract_skills_tool={
    "type":"function",
    "function":{
        "name":"extract_skills",
        "description":"提取简历上的专业技能：python、java、了解...、熟悉...",
        "parameters":{
            "type":"object",
            "properties": {
                "text": {"type": "string", "description": "简历文本"},
            },
            "required": ["text"],

        },
    },
}

def extract_experience(text:str)->dict:
    """
    从简历里面提取经历，包括项目经历、实习经历
    返回[{"项目经历一":"xxx"},{"项目经历二":"xxx"},{"实习经历一":"xxx"},{"实习经历二":"xxx"}]

    """
    # 思路： 先提取经历部分，分成项目经历和实习经历和自我评价，然后根据序号拆分，根据序号为结果的键名编号
    
    name={"Poject":"项目经历","Internship":"实习经历","Self-Evaluation":"自我评价"}
    # 获取所有值
    titles=list(name.values())
    result={}
    #根据值去写pattern enumerate获取列表的位置与对应的字符串
    for idx ,title in enumerate(titles):
        #根据下标，去确定下一个值，方便些前瞻断言
        if idx+1<len(titles):
            #需要使用re.escape()去将字符串里面的符号转义
            next_part = "|".join(re.escape(t) for t in titles[idx + 1:])
            pattern = rf"{re.escape(title)}\s*\n(.*?)(?={next_part})"
        else:
            # 要写贪婪和结尾约束\z
            pattern=rf'{re.escape(title)}\s*\n(.*)\z'
        
        match=re.search(pattern,text,re.DOTALL)

        if not match:
            result[title]=[]
            continue
        raw=match.group(1)
        parts=re.split(r'\d\.',raw)
        result[title] =[p.strip() for p in parts if p.strip()]
        
    return result

Extract_experience_tool={
    "type":"function",
    "function":{
        "name":"extract_experience",
        "description":"提取简历上的经历和自我评价：项目经历、实习经历、自我评价",
        "parameters":{
            "type":"object",
            "properties": {
                "text": {"type": "string", "description": "简历文本"},
            },
            "required": ["text"],

        },
    },
}

def analyze_resume(data:dict)->str:
    """
    分析简历，找出优缺点，给简历打分，并给出修改建议
    """
    messages=[
        {"role":"system","content":"分析简历，找出优缺点，给出修改建议"},
        {"role":"user","content":json.dumps(data, ensure_ascii=False, indent=2)},
    ]
            
    response = get_client().chat.completions.create(
        model=os.getenv("DEEPSEEK_MODEL"),
        messages=messages,
    )

    return response.choices[0].message.content

Analyze_resume_tool = {
    "type": "function",
    "function": {
        "name": "analyze_resume",
        "description": "分析简历优缺点并给出修改建议",
        "parameters": {
            "type": "object",
            "properties": {
                "data": {
                    "type": "object",
                    "description": "由 extract_contact、extract_skills、extract_experience 融合得到的简历结构化信息",
                },
            },
            "required": ["data"],
        },
    },
}

def match_jd(data: dict, jd_text: str) -> str:
    """
    将结构化简历数据与岗位 JD 做匹配分析。

    返回匹配度评估、优势短板及面试建议等文本。
    """
    if not data:
        return "未提供简历数据"
    if not jd_text or not jd_text.strip():
        return "未提供岗位 JD"

    resume_json = json.dumps(data, ensure_ascii=False, indent=2)
    messages = [
        {
            "role": "system",
            "content": (
                "你是招聘匹配分析助手。根据结构化简历数据与岗位 JD，"
                "评估匹配度（0-100）、是否适合该岗位、面试成功可能性，"
                "并列出匹配的技能/经历与缺口。"
            ),
        },
        {
            "role": "user",
            "content": f"【简历数据】\n{resume_json}\n\n【岗位 JD】\n{jd_text.strip()}",
        },
    ]

    response = get_client().chat.completions.create(
        model=os.getenv("DEEPSEEK_MODEL"),
        messages=messages,
    )

    return response.choices[0].message.content

Match_jd_tool = {
    "type": "function",
    "function": {
        "name": "match_jd",
        "description": "根据结构化简历数据与岗位 JD 分析匹配度，判断是否适合该岗位及面试成功可能性",
        "parameters": {
            "type": "object",
            "properties": {
                "data": {
                    "type": "object",
                    "description": "由 extract_contact、extract_skills、extract_experience 融合得到的简历结构化信息",
                },
                "jd_text": {
                    "type": "string",
                    "description": "用户提供的岗位描述（JD）全文",
                },
            },
            "required": ["data", "jd_text"],
        },
    },
}

ALL_TOOLS = [Extract_contact_tool,Extract_skills_tool,Extract_experience_tool,Analyze_resume_tool,Match_jd_tool]

if __name__ == "__main__":

    import sys
    from pathlib import Path

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    root = Path(__file__).resolve().parent.parent
    sample = root / "samples" / "resume_sample.txt"
    jd_sample = root / "samples" / "jd_sample.txt"

    text = sample.read_text(encoding="utf-8")
    jd_text = jd_sample.read_text(encoding="utf-8")

    print("=== extract_contact ===")
    print(extract_contact(text))
    print("=== extract_skills ===")
    print(extract_skills(text))
    print("=== extract_experience ===")
    print(extract_experience(text))

    data = {
        "contact": extract_contact(text),
        "skills": extract_skills(text),
        "experience": extract_experience(text),
    }

    print("=== analyze_resume ===")
    print(analyze_resume(data))

    print("=== match_jd ===")
    print(match_jd(data, jd_text))
