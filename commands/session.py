import re
from agent.memory import Memory
from itertools import zip_longest
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text


TRIGGER = "/session"
DESCRIPTION = "Open, switch, or delete sessions"
MAX_ROWS = 10
console = Console()

def session_command(memory: Memory):
    sessions = memory.list_sessions()

    if not sessions:
        print("No sessions found.")
        return

    answer = input(
        "You want to open(o) or delete(d) session? (o/d): "
    ).strip()

    if answer.lower() == "o":
        print("List of your sessions:")

        lines = []
        for i, s in enumerate(sessions, 1):
            name = re.sub(r"\s+", " ", str(s["name"]))
            name = "".join(ch for ch in name if ch.isprintable()).strip()
            lines.append(Text(f"{i:>2}. {name}"))

        chunks = [lines[i:i + MAX_ROWS] for i in range(0, len(lines), MAX_ROWS)]
        n_cols = len(chunks)

        col_width = max(12, (console.width - 4 - 4 * (n_cols - 1)) // n_cols)

        grid = Table.grid(padding=(0, 4))
        for _ in chunks:
            grid.add_column(width=col_width, no_wrap=True, overflow="ellipsis")

        for row in zip_longest(*chunks, fillvalue=""):
            grid.add_row(*row)

        console.print(Panel(grid, title="available-sessions-list", border_style="salmon1", expand=False))

        try:
            console.print(Panel(f"You have {len(sessions)} sessions", border_style="bright_magenta"))
            pick_session = int(input("Enter the number of the session you want to switch to: ")) - 1

            if pick_session == len(sessions):
                return

            if pick_session < 0 or pick_session >= len(sessions):
                raise ValueError("Invalide picked session. Pleas enter a valid number.")

            if memory.session:
                memory.save_session()
            new_session = sessions[pick_session]

            if new_session["session_id"] == memory.session.get("session_id"):
                print("Cannot switch to the current session.")
                return

            memory.switch_session(new_session['session_id'])
            print(f"Switched to session: {new_session['name']}")

        except ValueError as e:
            print(f"invalid input: {e}")
        return

    elif answer.lower() == "d":
        sessions = memory.list_sessions()
        print("List of you're sessions, which one you want to delete:")
        for index, session in enumerate(sessions, 1):
            print(f"{index}. {session['name']}")
        try:
            print(f"{len(sessions)} session(s) found.")
            pick_session_to_delete = int(input("Enter the number of the session you want to delete: ")) - 1

            if pick_session_to_delete < 0 or pick_session_to_delete >= len(sessions):
                raise ValueError("Invalide picked session. Pleas enter a valid number.")

            confirm_delete_session = input("Are you sure you want to delete this session? (y/n): ")

            if confirm_delete_session.lower() == "y":
                delete = sessions[pick_session_to_delete]

                if delete["session_id"] == memory.session.get("session_id"):
                    print("Cannot delete the current session.")
                    return

                print(f"\033[2;37mDeleting session: \"{delete['name']}\"\033[0m")
                memory.delete_session(delete['session_id'])
                print(f"Session: \"{delete['name']}\" successfully deleted.")
            else:
                print("Session deletion cancelled.")
                return

        except ValueError as e:
            print(f"invalid input: {e}")
        return
