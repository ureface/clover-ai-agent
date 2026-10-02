from agent.distillation import run_distillation
from config.loader import get_cfg
from commands.base import CommandContext


TRIGGER = "/compress"
DESCRIPTION = "Summarize the session into memory and trim old messages"
KEEP_LAST = 4

def compress_command(ctx: CommandContext):
    memory = ctx.memory

    if len(memory.get_history()) <= KEEP_LAST + 1:
        print("Nothing to compress yet.")
        return

    run_distillation(memory, ctx.provider)

    if memory.distilled_count() < len(memory.get_history()):
        print("Compression failed, history left untouched.")
        return

    memory.history = [memory.history[0]] + memory.history[-KEEP_LAST:]
    memory.set_distilled_count(len(memory.history))

    with open(get_cfg().ROOT_PATH) as f:
        memory.system_prompt = f.read().strip()

    memory.history[0]["content"] = memory.build_system_message()
    memory.save_session()
    print(f"Context compressed, kept the last {KEEP_LAST} messages.")
