import os

from commands.base import CommandContext
from agent.root_memory import Block, render_root, parse_blocks

try:
    import config.config_local as cfg
except ImportError:
    import config.settings as cfg


TRIGGER = "/prompt-system"
DESCRIPTION = "Prompt the agent with a system prompt"

ROOT_PATH = cfg.ROOT_PATH


def _save_global_prompt(new_prompt: str, blocks: list[Block]):
    with open(ROOT_PATH, "w") as f:
        f.write(render_root(new_prompt, blocks))


def _edit_prompt(ctx: CommandContext):
    new_prompt = input("Enter the new system prompt: ").strip()
    if new_prompt:
        ctx.memory.system_prompt = new_prompt
        ctx.memory.history[0]["content"] = ctx.memory.build_system_message()

        if os.path.exists(ROOT_PATH):
            with open(ROOT_PATH) as f:
                blocks = parse_blocks(f.read())
        else:
            blocks = []

        _save_global_prompt(new_prompt, blocks)
        print(f"System prompt updated to: {new_prompt}")


def prompt_system_command(ctx: CommandContext):
    root = ctx.memory.system_prompt
    if not root:
        print("No system prompt set.")
        return

    answer = input(
        "This is Agent Root (prompt-system). Read(r), Edit(y), or Skip(s)? (r/y/s): "
    ).strip().lower()

    if answer == "r":
        print(f"Current system prompt: {root}")
        answer = input("Edit(y) or Skip(s)? (y/s): ").strip().lower()

        if answer == "y":
            _edit_prompt(ctx)
        elif answer == "s":
            print("Skipping system prompt update.")
        else:
            print("Invalid input. Skipping system prompt update.")

    elif answer == "y":
        _edit_prompt(ctx)

    elif answer == "s":
        print("Skipping system prompt update.")

    else:
        print("Invalid input. Skipping system prompt update.")
