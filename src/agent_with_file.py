"""
简历分析 Agent（支持从文件路径读取简历）。

需要读简历文件时使用本文件；默认入口为 agent.py（纯文本输入）。

用法：
  python src/agent_with_file.py
  python src/agent_with_file.py --extract-only samples/resume_sample.txt
"""

import os
import sys
from pathlib import Path

import config  # noqa: F401 — 触发 load_dotenv

from openai import APIConnectionError

from tool_arguments import get_required_argument, parse_tool_arguments
from tools import (
    ALL_TOOLS,
    analyze_resume,
    client,
    extract_contact,
    extract_experience,
    extract_skills,
    match_jd,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SYSTEM_PROMPT = (
    "你是一个简历分析助手。"
    "你会根据用户传入的简历进行文本的提取，这里的文本提取只包括识别所有的文字，方便后面具体部分的提取。"
    "提取时你需要使用 extract_contact、extract_skills、extract_experience，不能自己去猜对应的文本内容。"
    "需要分析简历时，要调用 analyze_resume，不能跳过调用。"
    "需要与岗位进行匹配时，要调用 match_jd，不能跳过调用。"
    "回答时使用纯文本，不要使用 Markdown 格式（不要用 *、#、** 等符号）。"
)

EXTRACT_TOOLS = {"extract_contact", "extract_skills", "extract_experience"}
KNOWN_TOOLS = EXTRACT_TOOLS | {"analyze_resume", "match_jd"}


def load_resume_text(path_str: str) -> str:
    """从路径读取简历文本，相对路径以项目根目录为基准。"""
    path = Path(path_str.strip().strip('"').strip("'"))
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    if not path.is_file():
        raise FileNotFoundError(f"找不到简历文件: {path}")
    return path.read_text(encoding="utf-8")


def run_extract_only(resume_path: str) -> None:
    """本地测试 extract 工具，不调用 LLM。"""
    text = load_resume_text(resume_path)
    print(f"[已加载简历] {resume_path}，共 {len(text)} 字\n")

    print("=== extract_contact ===")
    print(extract_contact(text))
    print("=== extract_skills ===")
    print(extract_skills(text))
    print("=== extract_experience ===")
    print(extract_experience(text))


def run_tool(name: str, arguments: str, resume_text: str | None = None) -> str:
    if name not in KNOWN_TOOLS:
        return f"未知工具: {name}"

    args = {}
    if not (name in EXTRACT_TOOLS and resume_text is not None):
        parsed_args, error = parse_tool_arguments(arguments)
        if error:
            return error
        args = parsed_args or {}

    if name in EXTRACT_TOOLS:
        if resume_text is not None:
            text = resume_text
        else:
            text, error = get_required_argument(args, "text", str)
            if error:
                return error
        if name == "extract_contact":
            return str(extract_contact(text))
        if name == "extract_skills":
            return str(extract_skills(text))
        if name == "extract_experience":
            return str(extract_experience(text))

    if name == "analyze_resume":
        data, error = get_required_argument(args, "data", dict)
        if error:
            return error
        return str(analyze_resume(data))
    if name == "match_jd":
        data, error = get_required_argument(args, "data", dict)
        if error:
            return error
        jd_text, error = get_required_argument(args, "jd_text", str)
        if error:
            return error
        return str(match_jd(data, jd_text))
    return f"未知工具: {name}"


def chat_with_tools(user_input: str, resume_text: str | None = None) -> tuple[str, list[str]]:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_input},
    ]
    tool_calls_log: list[str] = []

    while True:
        try:
            response = client.chat.completions.create(
                model=os.getenv("DEEPSEEK_MODEL"),
                messages=messages,
                tools=ALL_TOOLS,
            )
        except APIConnectionError as e:
            raise RuntimeError(
                "无法连接 DeepSeek API（DNS/网络失败）。\n"
                "请检查：1) 网络是否正常  2) 代理/VPN  3) .env 中 DEEPSEEK_BASE_URL"
            ) from e

        msg = response.choices[0].message
        if msg.tool_calls:
            tool_names = [call.function.name for call in msg.tool_calls]
            tool_calls_log.extend(tool_names)
            print(f"[工具调用] {tool_names}")
            messages.append(msg)

            for call in msg.tool_calls:
                result = run_tool(call.function.name, call.function.arguments, resume_text)
                preview = result if len(result) <= 120 else result[:120] + "..."
                print(f"[工具结果] {call.function.name}: {preview}")

                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": result,
                })
            continue

        print("[未调用工具] 模型直接返回文本")
        return msg.content or "", tool_calls_log


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if len(sys.argv) > 1 and sys.argv[1] == "--extract-only":
        resume_path = sys.argv[2] if len(sys.argv) > 2 else "samples/resume_sample.txt"
        run_extract_only(resume_path)
        raise SystemExit(0)

    path_input = input("简历文件路径（回车则不用文件）: ").strip()
    resume_text = None

    if path_input:
        try:
            resume_text = load_resume_text(path_input)
            print(f"[已加载简历] {path_input}，共 {len(resume_text)} 字")
        except FileNotFoundError as e:
            print(e)
            raise SystemExit(1) from e

    question = input("你: ").strip() or "请分析这份简历"
    if resume_text:
        user_input = f"{question}\n\n【简历原文】\n{resume_text}"
    else:
        user_input = question

    try:
        answer, tool_calls_log = chat_with_tools(user_input, resume_text=resume_text)
    except RuntimeError as e:
        print(f"错误: {e}")
        raise SystemExit(1) from e

    print(f"AI: {answer}")
    if tool_calls_log:
        print(f"[工具记录] {tool_calls_log}")
