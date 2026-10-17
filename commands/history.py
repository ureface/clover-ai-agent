from commands.base import CommandContext
from rich.panel import Panel
from rich.console import Console
from rich.markup import escape


TRIGGER = "/history"
DESCRIPTION = "Display the conversation history for the current session"
console = Console()

def history_command(ctx: CommandContext):
    labels = {"user": "You", "assistant": "Agent"}
    lines = []

    for message in ctx.memory.get_history():
        if message["role"] == "system":
            continue

        label = labels.get(message["role"], message["role"])
        lines.append(f"[dim]{label}: {escape(message['content'])}[/dim]")

    if not lines:
        console.print(Panel("Your history is empty (or you cleared it with /clear).", title="History"))
        return

    console.print(Panel("\n".join(lines), title="History"))
