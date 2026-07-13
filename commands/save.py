from commands.base import CommandContext


TRIGGER = "/save"
DESCRIPTION = "Manually save the current session"


def save_command(ctx: CommandContext):
    ctx.memory.save_session()
    print("Session saved.")
