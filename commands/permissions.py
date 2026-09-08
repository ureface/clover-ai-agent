import json
from pathlib import Path
from rich.panel import Panel
from rich.table import Table
from rich.console import Console


TRIGGER = "/permissions"
DESCRIPTION = "Possibility to edit allowed/paused shell commands for current session"
DEFAULT_ALLOWED_COMMANDS = ["ls", "pwd", "cat", "head", "tail", "find", "grep", "wc", "mkdir", "touch", "cp", "mv", "python3", "node", "npm", "echo", "env", "which", "whoami", "df", "du", "ps", "sed", "awk", "sort", "uniq", "cut"]
console = Console()

ALLOWED_COMMANDS = set(DEFAULT_ALLOWED_COMMANDS)
PAUSED_COMMANDS: set = set()

CONFIG_PATH = Path.home() / ".agentx" / "permissions.json"

def _load():
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text())
            return set(data.get("allowed", DEFAULT_ALLOWED_COMMANDS)), set(data.get("paused", []))
        except (json.JSONDecodeError, OSError):
            pass
    return set(DEFAULT_ALLOWED_COMMANDS), set()

def _save():
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(
        {"allowed": sorted(ALLOWED_COMMANDS), "paused": sorted(PAUSED_COMMANDS)},
        indent=2,
    ))
    return CONFIG_PATH

ALLOWED_COMMANDS, PAUSED_COMMANDS = _load()

def is_allowed_list(command: str) -> bool:
    tokens = command.split()
    if not tokens:
        return False
    return tokens[0] in ALLOWED_COMMANDS and tokens[0] not in PAUSED_COMMANDS

def permissions_command(args: str = ""):
    parts = args.split()
    sub = parts[0] if parts else "list"

    if sub == "add" and len(parts) > 1:
        ALLOWED_COMMANDS.add(parts[1])
        PAUSED_COMMANDS.discard(parts[1])
        _save()
    elif sub == "pause" and len(parts) > 1:
        PAUSED_COMMANDS.add(parts[1])
        _save()
    else:
        allowed = sorted(ALLOWED_COMMANDS - PAUSED_COMMANDS)
        paused = sorted(PAUSED_COMMANDS)
        rows = max(len(allowed), len(paused))

        table = Table(show_header=True, box=None, padding=(0, 2))
        table.add_column("Allowed", style="bold")
        table.add_column("Paused", style="dim")

        for i in range(rows):
            left = allowed[i] if i < len(allowed) else ""
            right = paused[i] if i < len(paused) else ""
            table.add_row(left, right)

        console.print(Panel(table, title="/permissions", border_style="salmon1"))
