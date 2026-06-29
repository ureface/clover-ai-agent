from commands.base import CommandContext

TRIGGER = "/prompt-session"
DESCRIPTION = "Displays the current prompt to the user, editable."

def prompt_session_command(ctx: CommandContext):
    current = ctx.memory.session
    if current["system_prompt"]:
        print(f"Current prompt: {current['system_prompt']}")
    else:
        print("No system prompt set.")

    answer = input("Edit prompt? (y/n): ").strip().lower()

    if answer == "y":
        new_prompt = input("Enter new session prompt: ").strip()
        if new_prompt:
            ctx.memory.session["system_prompt"] = new_prompt
            ctx.memory.system_prompt = new_prompt
            ctx.memory.history[0]["content"] = new_prompt
            ctx.memory.save_session()
            print("Prompt updated.")

    else:
        print("Escaped from /prompt-session...")
        return
