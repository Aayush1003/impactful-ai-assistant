"""Core assistant — wraps an OpenAI chat model with tool-call support."""

from __future__ import annotations

import json
import os

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None  # type: ignore[assignment,misc]

from .tools import call_tool, list_tools

_SYSTEM_PROMPT = """\
You are Impactful, a helpful AI assistant focused on providing clear, accurate,
and actionable answers. You have access to tools — use them when they would give
a better answer than relying on memory alone.

When you decide to call a tool, respond with ONLY a JSON object on a single line:
{"tool": "<name>", "args": {<arguments>}}

Otherwise respond normally in plain text.\
"""


class Assistant:
    """Stateful conversational assistant with tool support.

    Args:
        model: OpenAI model name. Defaults to the IMPACTFUL_MODEL env var or
               ``gpt-4o``.
        api_key: OpenAI API key. Defaults to the OPENAI_API_KEY env var.
    """

    def __init__(self, model: str | None = None, api_key: str | None = None) -> None:
        self.model = model or os.getenv("IMPACTFUL_MODEL", "gpt-4o")
        self._client = OpenAI(api_key=api_key) if OpenAI else None
        self._history: list[dict[str, str]] = [
            {"role": "system", "content": _SYSTEM_PROMPT}
        ]

    def chat(self, user_message: str) -> str:
        """Send a message and return the assistant's reply."""
        self._history.append({"role": "user", "content": user_message})
        reply = self._complete()
        self._history.append({"role": "assistant", "content": reply})
        return reply

    def reset(self) -> None:
        """Clear conversation history (keeps the system prompt)."""
        self._history = [self._history[0]]

    @property
    def history(self) -> list[dict[str, str]]:
        """Read-only view of the conversation history."""
        return list(self._history)

    def _complete(self) -> str:
        if self._client is None:
            return "[impactful] OpenAI is not installed. Run: pip install openai"

        tools_hint = (
            "Available tools:\n"
            + "\n".join(f"- {t['name']}: {t['description']}" for t in list_tools())
        )
        max_turns = 5
        for _ in range(max_turns):
            augmented = list(self._history)
            augmented[-1] = {
                "role": "user",
                "content": self._history[-1]["content"] + f"\n\n{tools_hint}",
            }
            response = self._client.chat.completions.create(
                model=self.model,
                messages=augmented,  # type: ignore[arg-type]
                max_tokens=int(os.getenv("IMPACTFUL_MAX_TOKENS", "2048")),
            )
            text = response.choices[0].message.content or ""
            stripped = text.strip()
            if stripped.startswith("{") and '"tool"' in stripped:
                try:
                    payload = json.loads(stripped)
                    result = call_tool(payload.get("tool", ""), payload.get("args", {}))
                    self._history.append({"role": "assistant", "content": stripped})
                    self._history.append({"role": "user", "content": f"[tool result] {result}"})
                    continue
                except json.JSONDecodeError:
                    pass
            return text

        return "[impactful] Reached tool call limit without a final answer."
