"""Tool registry — register and invoke named tools the assistant can call."""

from __future__ import annotations

import datetime
import json
from typing import Any, Callable

# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

_registry: dict[str, dict[str, Any]] = {}


def tool(name: str, description: str):
    """Decorator that registers a function as an assistant tool.

    Usage::

        @tool("get_time", "Return the current UTC date and time.")
        def get_time() -> str:
            ...
    """
    def decorator(fn: Callable) -> Callable:
        _registry[name] = {"fn": fn, "description": description}
        return fn
    return decorator


def list_tools() -> list[dict[str, str]]:
    """Return tool metadata suitable for passing to an LLM."""
    return [{"name": k, "description": v["description"]} for k, v in _registry.items()]


def call_tool(name: str, arguments: dict[str, Any] | None = None) -> str:
    """Invoke a registered tool by name and return its string result."""
    if name not in _registry:
        return f"[tool error] Unknown tool: {name!r}"
    try:
        result = _registry[name]["fn"](**(arguments or {}))
        return str(result)
    except Exception as exc:  # noqa: BLE001
        return f"[tool error] {exc}"


# ---------------------------------------------------------------------------
# Built-in tools
# ---------------------------------------------------------------------------

@tool("get_current_time", "Return the current UTC date and time in ISO 8601 format.")
def get_current_time() -> str:
    return datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z"


@tool("calculate", "Evaluate a safe arithmetic expression and return the result.")
def calculate(expression: str) -> str:
    allowed = set("0123456789 +-*/(). ")
    if not all(c in allowed for c in expression):
        raise ValueError(f"Unsafe characters in expression: {expression!r}")
    return str(eval(expression))  # noqa: S307 — guarded above


@tool("json_format", "Pretty-print a JSON string.")
def json_format(data: str) -> str:
    return json.dumps(json.loads(data), indent=2)
