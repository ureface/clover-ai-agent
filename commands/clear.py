from commands.base import CommandContext


TRIGGER = "/clear"

def clear_command(ctx: CommandContext):
    ctx.memory.clear_history()
    ctx.memory.save_session()
    print("History cleared.")
