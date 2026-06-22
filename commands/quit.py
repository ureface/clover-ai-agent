from commands.base import CommandContext

TRIGGER = "/quit"

def quit_command(ctx: CommandContext):
    ctx.memory.save_session()
    ctx.should_quit = True
