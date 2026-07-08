"""Shared runtime safeguards for the resume analysis agents."""

import os

DEFAULT_MAX_TOOL_ROUNDS = 8
_TRUTHY = {"1", "true", "yes", "on"}


class ToolLoopLimitExceeded(RuntimeError):
    """Raised when the model keeps requesting tools instead of finishing."""


def max_tool_rounds_from_env() -> int:
    """Return the configured tool-round cap, falling back to a safe default."""
    raw_value = os.getenv("AGENT_MAX_TOOL_ROUNDS", "").strip()
    if not raw_value:
        return DEFAULT_MAX_TOOL_ROUNDS

    try:
        value = int(raw_value)
    except ValueError:
        return DEFAULT_MAX_TOOL_ROUNDS

    return max(1, value)


def ensure_tool_round_allowed(completed_rounds: int, max_tool_rounds: int) -> None:
    if completed_rounds >= max_tool_rounds:
        raise ToolLoopLimitExceeded(
            f"工具调用轮次超过上限 {max_tool_rounds}，已停止以避免循环。"
        )


def tool_result_debug_enabled() -> bool:
    return os.getenv("AGENT_DEBUG_TOOL_RESULTS", "").strip().lower() in _TRUTHY


def format_tool_result_log(tool_name: str, result: str) -> str:
    """Avoid putting resume PII into production logs unless explicitly enabled."""
    if not tool_result_debug_enabled():
        return f"[工具结果] {tool_name}: <hidden>"

    preview = result if len(result) <= 120 else result[:120] + "..."
    return f"[工具结果] {tool_name}: {preview}"
