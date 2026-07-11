"""简历分析 Agent 主入口（纯文本输入）。"""

import os
import sys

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

KNOWN_TOOLS = {
    "extract_contact",
    "extract_skills",
    "extract_experience",
    "analyze_resume",
    "match_jd",
}

SYSTEM_PROMPT = (
    "你是一个简历分析助手。"
    "你会根据用户传入的简历进行文本的提取，这里的文本提取只包括识别所有的文字，方便后面具体部分的提取。"
    "提取时你需要使用 extract_contact、extract_skills、extract_experience，不能自己去猜对应的文本内容。"
    "需要分析简历时，要调用 analyze_resume，不能跳过调用。"
    "需要与岗位进行匹配时，要调用 match_jd，不能跳过调用。"
    "回答时使用纯文本，不要使用 Markdown 格式（不要用 *、#、** 等符号）。"
)


def run_tool(name: str, arguments: str) -> str:
    """根据模型传来的工具名和 JSON 参数，执行对应函数，返回执行结果。"""
    if name not in KNOWN_TOOLS:
        return f"未知工具: {name}"

    args, error = parse_tool_arguments(arguments)
    if error:
        return error
    args = args or {}

    if name == "extract_contact":
        text, error = get_required_argument(args, "text", str)
        if error:
            return error
        return str(extract_contact(text))
    if name == "extract_skills":
        text, error = get_required_argument(args, "text", str)
        if error:
            return error
        return str(extract_skills(text))
    if name == "extract_experience":
        text, error = get_required_argument(args, "text", str)
        if error:
            return error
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


def chat_with_tools(user_input: str) -> tuple[str, list[str]]:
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
                "无法连接 DeepSeek API，请检查网络、代理和 .env 中的 DEEPSEEK_BASE_URL。"
            ) from e

        msg = response.choices[0].message
        if msg.tool_calls:
            tool_names = [call.function.name for call in msg.tool_calls]
            tool_calls_log.extend(tool_names)
            print(f"[工具调用] {tool_names}")
            messages.append(msg)

            for call in msg.tool_calls:
                result = run_tool(call.function.name, call.function.arguments)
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

    question = input("你: ")
    try:
        answer, tool_calls_log = chat_with_tools(question)
    except RuntimeError as e:
        print(f"错误: {e}")
        raise SystemExit(1) from e

    print(f"AI: {answer}")
    if tool_calls_log:
        print(f"[工具记录] {tool_calls_log}")
