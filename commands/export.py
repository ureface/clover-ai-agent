import re
from pathlib import Path
from rich.console import Console
from commands.base import CommandContext


TRIGGER = "/export"
DESCRIPTION = "Save session conversation to .md file"
EXPORT_DIR = Path.home() / ".agentx" / "exports"
console = Console()

def _safe_name(name: str) -> str:
    cleaned = re.sub(r"[^\w\- ]", "", name).strip().replace(" ", "_")
    return cleaned or "session"

def export_command(ctx: CommandContext):
    session = ctx.memory.session
    labels = {"user": "You", "assistant": "Agent"}
    parts = []

    for message in ctx.memory.get_history():
        if message["role"] == "system":
            continue

        label = labels.get(message["role"], message["role"].capitalize())
        parts.append(f"**{label}:**\n\n{message['content']}")

    if not parts:
        print("Nothing to export, no messages in current session.")
        return

    name = str(session.get("name", "session"))
    short_id = str(session.get("session_id", ""))[:8]
    filename = f"{_safe_name(name)}_{short_id}.md"

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / filename

    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {name}\n\n")
        f.write("\n\n---\n\n".join(parts))

    console.print(f"Conversation saved to: {path}", markup=False)
    console.print(f"Export folder: {EXPORT_DIR}", markup=False)
