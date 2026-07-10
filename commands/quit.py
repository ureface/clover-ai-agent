from commands.base import CommandContext


TRIGGER = "/quit"
DESCRIPTION = "Save and exit the agent"


def quit_command(ctx: CommandContext):
    ctx.memory.save_session()
    ctx.should_quit = True
