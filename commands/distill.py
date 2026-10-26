from commands.base import CommandContext
from agent.distillation import run_distillation


TRIGGER = "/distill"
DESCRIPTION = "Summarize the session into memory"

def distill_session(ctx: CommandContext):
    memory = ctx.memory
    before = memory.distilled_count()

    print("\033[2;37mDistilling...\033[0m")

    run_distillation(memory, ctx.provider)

    if memory.distilled_count() == before:
        print("Nothing was distilled (too few messages, nothing new, or it failed).")
        return

    count = memory.session.get("distill_count", 0)
    if not isinstance(count, int):
        count = 0

    memory.session["distill_count"] = count + 1
    memory.save_session()
    print("Memory updated.")
