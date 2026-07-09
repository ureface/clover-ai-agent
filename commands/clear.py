from commands.base import CommandContext


TRIGGER = "/clear"
DESCRIPTION = "Reset conversation history for the current session"


def clear_command(ctx: CommandContext):
    ctx.memory.clear_history()
    ctx.memory.save_session()
    print("History cleared.")
