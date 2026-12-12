"""Tests for the tool registry and built-in tools."""

import json

from impactful.tools import call_tool, list_tools, tool


def test_list_tools_returns_builtins():
    names = {t["name"] for t in list_tools()}
    assert "get_current_time" in names
    assert "calculate" in names
    assert "json_format" in names


def test_get_current_time_format():
    result = call_tool("get_current_time")
    assert result.endswith("Z")
    assert "T" in result


def test_calculate_basic():
    assert call_tool("calculate", {"expression": "2 + 2"}) == "4"
    assert call_tool("calculate", {"expression": "10 * (3 + 2)"}) == "50"


def test_calculate_rejects_unsafe():
    result = call_tool("calculate", {"expression": "import os"})
    assert "Unsafe" in result or "tool error" in result


def test_json_format():
    raw = '{"b": 2, "a": 1}'
    result = call_tool("json_format", {"data": raw})
    parsed = json.loads(result)
    assert parsed == {"a": 1, "b": 2}


def test_unknown_tool():
    result = call_tool("does_not_exist")
    assert "Unknown tool" in result


def test_custom_tool_registration():
    @tool("echo", "Return the input unchanged.")
    def echo(text: str) -> str:
        return text

    assert call_tool("echo", {"text": "hello"}) == "hello"
    assert any(t["name"] == "echo" for t in list_tools())
