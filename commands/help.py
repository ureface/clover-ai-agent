from commands import session, title, distill, prompt_session, compress, prompt_system, status, list_tools, history, clear, save, model, quit, help, retry, file, permissions, provider, files_tree, export
from rich.panel import Panel
from rich.console import Console


TRIGGER = "/help"
COMMANDS = [provider, model, session, distill, prompt_session, prompt_system, compress, export, files_tree, file, list_tools, permissions, status, title, history, retry, save, clear, help, quit]
DESCRIPTION = "Show all available commands and their descriptions"
console = Console()

def help_command():
    lines = []

    for cmd in COMMANDS:
        cmd_trigger = cmd.TRIGGER
        cmd_desc = cmd.DESCRIPTION
        info = f"{cmd_trigger} — {cmd_desc}"
        lines.append(f"[dim]{info}[/dim]")

    console.print(Panel("\n".join(lines), title="/help center", border_style="salmon1"))
