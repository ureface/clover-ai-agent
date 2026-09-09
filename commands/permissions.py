from rich.panel import Panel
from rich.table import Table
from rich.console import Console
from tools import approval


TRIGGER = "/permissions"
DESCRIPTION = "Possibility to edit allowed/paused shell commands for current session"
console = Console()

def permissions_command(args: str = ""):
    parts = args.split()
    sub = parts[0] if parts else "list"

    if sub == "add" and len(parts) > 1:
        approval.ALLOWED_COMMANDS.add(parts[1])
        approval.PAUSED_COMMANDS.discard(parts[1])
        approval.REMOVED_COMMANDS.discard(parts[1])
        approval._save()
    elif sub == "pause" and len(parts) > 1:
        approval.PAUSED_COMMANDS.add(parts[1])
        approval.REMOVED_COMMANDS.discard(parts[1])
        approval._save()
    elif sub == "remove" and len(parts) > 1:
        approval.REMOVED_COMMANDS.add(parts[1])
        approval.PAUSED_COMMANDS.discard(parts[1])
        approval._save()
    else:
        allowed = sorted(approval.ALLOWED_COMMANDS - approval.PAUSED_COMMANDS - approval.REMOVED_COMMANDS)
        paused = sorted(approval.PAUSED_COMMANDS)
        removed = sorted(approval.REMOVED_COMMANDS)
        rows = max(len(allowed), len(paused), len(removed))

        table = Table(show_header=True, box=None, padding=(0, 2))
        table.add_column("Allowed", style="green")
        table.add_column("Paused", style="dim")
        table.add_column("Removed", style="red")

        for i in range(rows):
            left = allowed[i] if i < len(allowed) else ""
            mid = paused[i] if i < len(paused) else ""
            right = removed[i] if i < len(removed) else ""
            table.add_row(left, mid, right)

        console.print(Panel(table, title="/permissions", border_style="salmon1"))
