from commands.base import CommandContext


TRIGGER = "/retry"
DESCRIPTION = "Resend the last user message to the agent"


def retry_command(ctx: CommandContext):
    provider = ctx.provider
    last_user_message = next((m for m in reversed(ctx.memory.history) if m["role"] == "user"), None)

    if last_user_message:
        if ctx.memory.history[-1]["role"] == "assistant":
            ctx.memory.history.pop()
        print("/retry used — resending: ")
        print(last_user_message["content"])
        response = provider.chat(ctx.memory.get_history(), stream=True)

        if response["type"] == "message":
            ctx.memory.add_message("assistant", response["content"])

    else:
        print("Nothing to retry, you have zero messages in current session.")
