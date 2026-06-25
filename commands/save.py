from commands.base import CommandContext

TRIGGER = "/save"

def save_command(ctx: CommandContext):
    ctx.memory.save_session()
    print("Session saved.")
