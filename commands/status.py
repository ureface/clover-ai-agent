from rich.panel import Panel
from rich.table import Table
from rich.console import Console
from datetime import datetime
from commands.base import CommandContext
from llm.ollama_provider import OllamaProvider
from typing import cast


TRIGGER = "/status"
DESCRIPTION = "Display current session info"
console = Console()

def format_date(raw: str) -> str:
    return datetime.fromisoformat(raw).strftime("%Y-%m-%d %H:%M")

def status_command(ctx: CommandContext):
    session_status = ctx.memory.session
    model = ctx.provider.model
    tools_label ="tools: [green]supported[green]" if ctx.provider.supports_tools() else "tools: [red]not supported[red]"
    history = ctx.memory.get_history()
    user_count = sum(1 for m in history if m["role"] == "user")
    assistant_count = sum(1 for m in history if m["role"] == "assistant")
    messages_sum = user_count + assistant_count
    token_count = cast(int, session_status['token_count'])
    context_limit = cast(int, session_status['context_limit'])
    pct = token_count / context_limit * 100 if context_limit else 0.0
    pct_style = "green" if pct < 50 else "yellow" if pct < 80 else "red"

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Field", style="dim")
    table.add_column("Value", style="bold")

    table.add_row("ID", str(session_status["session_id"]))
    table.add_row("Name", str(session_status["name"]))
    table.add_row("Model", f"{model} [dim]|[/dim] {tools_label}")
    table.add_row("Created", format_date(str(session_status["created_at"])))
    table.add_row("Last Active", format_date(str(session_status["last_active"])))
    table.add_row("Distilled", str(session_status.get("distill_count", 0)))
    table.add_row("Messages", f"All: {messages_sum} [dim]|[/dim] User: {user_count} [dim]|[/dim] Agent: {assistant_count}")
    table.add_row("Context Window",f"{token_count}/{context_limit} [dim]|[/dim] [{pct_style}]{pct:.1f}%[/{pct_style}]")

    console.print(Panel(table, title="Session Status", border_style="salmon1"))
