from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.tree import Tree
from tools.file_tool import PROJECT_ROOT


TRIGGER = "/files-tree"
DESCRIPTION = "Show the current directory files tree the agent has access to"
console = Console()

IGNORED = {"__pycache__", ".git", "venv", ".venv", ".pytest_cache",
           ".ropeproject", ".mypy_cache", ".idea", ".zed", ".DS_Store"}
MAX_DEPTH = 4

def _visible(path: Path) -> bool:
    return path.name not in IGNORED and not path.name.endswith('.pyc')

def _add_nodes(tree: Tree, directory: Path, depth: int, show_files: bool) -> None:
    if depth > MAX_DEPTH:
        tree.add("[dim]...[/dim]")
        return

    try:
        entries = sorted(
            (p for p in directory.iterdir() if _visible(p)),
            key=lambda p: (p.is_file(), p.name.lower())
        )
    except PermissionError:
        tree.add("[red]permission denied[/red]")
        return

    for entry in entries:
        if entry.is_dir():
            branch = tree.add(f"📂 [bold]{entry.name}[/bold]")
            _add_nodes(branch, entry, depth + 1, show_files)

        if show_files:
            tree.add(f"📄 {entry.name}")

def files_tree_command(args: str = ""):
    mode = args.strip().lower()
    if mode not in ("dirs", "all"):
        mode = input("Show (dirs) folders only or (all) folders + files? (dirs/all): ").strip().lower()

    if mode not in ("dirs", "all"):
        print("Invalid option. Use 'dirs' or 'all'.")
        return

    tree = Tree(f"📂 [bold green]{PROJECT_ROOT.name}[/bold green]", guide_style="dim")
    _add_nodes(tree, PROJECT_ROOT, 1, show_files=(mode == "all"))
    console.print(Panel(tree, title=f"/files-tree ({mode})", border_style="salmon1"))
