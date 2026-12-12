"""CLI entrypoint — `impactful` command."""

from __future__ import annotations

import sys

try:
    import click
    from rich.console import Console
    from rich.markdown import Markdown
    from rich.panel import Panel
except ImportError:
    click = None  # type: ignore[assignment]

from .assistant import Assistant


def _no_deps() -> None:
    print("Missing dependencies. Run:  pip install 'impactful-ai-assistant[dev]'")
    sys.exit(1)


if click is None:
    def main() -> None:  # type: ignore[misc]
        _no_deps()
else:
    console = Console()

    @click.group(invoke_without_command=True)
    @click.pass_context
    def main(ctx: click.Context) -> None:  # type: ignore[misc]
        """Impactful AI Assistant — an extensible, tool-augmented CLI assistant."""
        if ctx.invoked_subcommand is None:
            ctx.invoke(chat)

    @main.command()
    @click.option("--model", default=None, help="OpenAI model to use.")
    def chat(model: str | None) -> None:
        """Start an interactive chat session."""
        assistant = Assistant(model=model)
        console.print(
            Panel(
                "[bold cyan]Impactful AI Assistant[/bold cyan]\n"
                "Type [bold]exit[/bold] or [bold]quit[/bold] to end. "
                "Type [bold]reset[/bold] to clear history.",
                expand=False,
            )
        )
        while True:
            try:
                user_input = console.input("[bold green]You:[/bold green] ").strip()
            except (EOFError, KeyboardInterrupt):
                console.print("\n[dim]Goodbye.[/dim]")
                break
            if not user_input:
                continue
            if user_input.lower() in {"exit", "quit"}:
                console.print("[dim]Goodbye.[/dim]")
                break
            if user_input.lower() == "reset":
                assistant.reset()
                console.print("[dim]History cleared.[/dim]")
                continue
            reply = assistant.chat(user_input)
            console.print(Markdown(reply))

    @main.command("tools")
    def list_tools_cmd() -> None:
        """List all registered tools."""
        from .tools import list_tools
        for t in list_tools():
            console.print(f"[bold]{t['name']}[/bold]: {t['description']}")
