from commands.base import CommandContext


TRIGGER = "/prompt-session"
DESCRIPTION = "Displays the current prompt to the user, editable."


def prompt_session_command(ctx: CommandContext):
    current = ctx.memory.session["session_prompt"]

    if current:
        print(f"Current session prompt: {current}")
    else:
        print("No system prompt set.")

    answer = input("Edit prompt? (y/n): ").strip().lower()

    if answer == "y":
        new_prompt = input("Enter new session prompt: ").strip()

        if new_prompt:
            ctx.memory.session["session_prompt"] = new_prompt
            ctx.memory.session_prompt = new_prompt
            ctx.memory.history[0]["content"] = ctx.memory.build_system_message()
            ctx.memory.save_session()
            print("Prompt updated.")

    else:
        print("Escaped from /prompt-session...")
        return
