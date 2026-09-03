from rich.panel import Panel
from rich.table import Table
from rich.console import Console
from datetime import datetime
from commands.base import CommandContext


TRIGGER = "/status"
DESCRIPTION = "Display current session info"
console = Console()

def format_date(raw: str) -> str:
    return datetime.fromisoformat(raw).strftime("%Y-%m-%d %H:%M")

def status_command(ctx: CommandContext):
    session_status = ctx.memory.session

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Field", style="dim")
    table.add_column("Value", style="bold")

    table.add_row("ID", str(session_status["session_id"]))
    table.add_row("Name", str(session_status["name"]))
    table.add_row("Model", str(session_status["model"]))
    table.add_row("Created", format_date(str(session_status["created_at"])))
    table.add_row("Last Active", format_date(str(session_status["last_active"])))
    table.add_row("Context Window", f"{session_status['token_count']}/{session_status['context_limit']}")

    console.print(Panel(table, title="Session Status", border_style="salmon1"))
