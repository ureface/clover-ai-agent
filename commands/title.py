from commands.base import CommandContext


TRIGGER = "/title"
DESCRIPTION = "Rename the current session"


def title_command(ctx: CommandContext):
    input_new_title = input(
        "Enter a new title for current session: "
    ).strip()

    ctx.memory.retitled_session(new_title=input_new_title)
    print(f"Title updated to: {input_new_title}")
