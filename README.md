# Impactful AI Assistant

An impact-focused, tool-augmented AI assistant you can run from the terminal. Built with extensibility in mind — add your own tools with a single decorator.

---

## Features

- **Interactive CLI** — conversational chat with history and reset
- **Tool registry** — register Python functions as callable tools the LLM can invoke
- **Built-in tools** — current time, arithmetic calculator, JSON formatter
- **OpenAI-backed** — works with any `openai`-compatible model (default: `gpt-4o`)
- **Easy to extend** — one `@tool(...)` decorator and your function is available to the assistant

---

## Quick Start

```bash
# 1. Clone
git clone https://github.com/Aayush1003/impactful-ai-assistant.git
cd impactful-ai-assistant

# 2. Install
pip install -e ".[dev]"

# 3. Set your API key
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# 4. Run
impactful
```

---

## Usage

```
impactful          # start interactive chat (default)
impactful chat     # same as above
impactful tools    # list all registered tools
```

Inside a chat session:

| Input   | Action                        |
|---------|-------------------------------|
| `reset` | Clear conversation history    |
| `exit`  | End the session               |
| `quit`  | End the session               |

---

## Adding a Custom Tool

```python
# my_tools.py
from impactful.tools import tool

@tool("get_weather", "Return the current weather for a city.")
def get_weather(city: str) -> str:
    # call a weather API here
    return f"Sunny, 22°C in {city}"
```

Import this module before starting the assistant and the tool is automatically available.

---

## Project Structure

```
impactful-ai-assistant/
├── src/
│   └── impactful/
│       ├── __init__.py      # package metadata
│       ├── assistant.py     # core Assistant class
│       ├── cli.py           # Click-based CLI
│       └── tools.py         # tool registry + built-in tools
├── tests/
│   └── test_tools.py        # pytest suite
├── .env.example             # environment variable template
├── pyproject.toml           # build config and dependencies
└── README.md
```

---

## Configuration

All settings are read from environment variables (or a `.env` file):

| Variable               | Default  | Description                    |
|------------------------|----------|--------------------------------|
| `OPENAI_API_KEY`       | —        | Your OpenAI API key (required) |
| `IMPACTFUL_MODEL`      | `gpt-4o` | Model to use                   |
| `IMPACTFUL_MAX_TOKENS` | `2048`   | Max tokens per response        |

---

## Running Tests

```bash
pytest
```

---

## License

MIT
