from rich.panel import Panel
from rich.console import Console
from tools.registry import ToolRegistry


TRIGGER = "/tools"
DESCRIPTION = "List all tools available to the agent"
console = Console()

def list_tools_command(registry: ToolRegistry):
    lines = []

    for tool in registry.list():
        info = f"{tool.name} — {tool.description}"
        lines.append(f"[dim]{info}[/dim]")

    console.print(Panel("\n".join(lines), title="/tools available", border_style="salmon1"))
