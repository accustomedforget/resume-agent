"""Helpers for validating model-generated tool call arguments."""

from __future__ import annotations

import json
from typing import Any


def parse_tool_arguments(arguments: str | None) -> tuple[dict[str, Any] | None, str | None]:
    """Parse tool arguments into a JSON object or return a model-readable error."""
    try:
        parsed = json.loads(arguments or "{}")
    except (json.JSONDecodeError, TypeError):
        return None, "工具参数 JSON 无效，请重新生成合法的 JSON 对象。"

    if not isinstance(parsed, dict):
        return None, "工具参数必须是 JSON 对象。"

    return parsed, None


def get_required_argument(
    args: dict[str, Any],
    name: str,
    expected_type: type,
) -> tuple[Any | None, str | None]:
    """Fetch a required argument and validate its type."""
    if name not in args:
        return None, f"缺少工具参数: {name}"

    value = args[name]
    if not isinstance(value, expected_type):
        return None, f"工具参数 {name} 类型错误，应为 {expected_type.__name__}"

    return value, None
