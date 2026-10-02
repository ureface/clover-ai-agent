import os
from agent.root_memory import Block, parse_blocks, parse_preamble, render_root, upsert
from config.loader import get_cfg


cfg = get_cfg()

def run_distillation(memory, provider):
    if not should_distill(memory.get_history(), cfg.MIN_USER_MESSAGES):
        return

    if os.path.exists(cfg.ROOT_PATH):
        with open(cfg.ROOT_PATH) as f:
            content = f.read()
    else:
        content = ""

    existing_blocks = parse_blocks(content) if content else []
    session_id = memory.session.get("session_id", "")
    previous_block = next((b for b in existing_blocks if b.session_id == session_id), None)
    new_messages = memory.get_new_messages(memory.distilled_count())

    if not new_messages:
        return

    try:
        raw = call_distill(provider, previous_block, new_messages)
        new_block = parse_distillation(raw, session_id)
    except (IndexError, ValueError) as e:
        print(f"(distillation skipped: {e})")
        return

    updated_blocks = upsert(existing_blocks, new_block, max_size=6)
    preamble = parse_preamble(content) or cfg.SYSTEM_PROMPT

    with open(cfg.ROOT_PATH, "w") as f:
        f.write(render_root(preamble, updated_blocks))
    memory.set_distilled_count(len(memory.get_history()))

def should_distill(history: list[dict], min_user_messages: int) -> bool:
    user_messages = sum(1 for m in history if m["role"] == "user")
    return user_messages >= min_user_messages

def build_distill_prompt(previous_block: Block | None, new_messages: list[dict]) -> list[dict]:
    system = (
        "Summarize the conversation into this exact format, "
        "with a blank line between each section as shown:\n"
        "### <short title>\n"
        "\n"
        "- <fact 1>\n"
        "- <fact 2>\n"
        "\n"
        "Open: <optional open thread, or omit this line>\n"
        "Output nothing else."
    )

    if previous_block:
        prior_text = f"### {previous_block.title}\n" + "\n".join(f"- {f}" for f in previous_block.facts)
    else:
        prior_text = "No previous summary."

    convo_text = "\n".join(f"{m['role']}: {m['content']}" for m in new_messages)
    user = f"Previous summary:\n{prior_text}\n\nNew messages:\n{convo_text}"

    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]

def call_distill(provider, previous_block, new_messages):
    messages = build_distill_prompt(previous_block, new_messages)
    response = provider.chat(messages)
    return response["content"]

def parse_distillation(raw: str, session_id: str) -> Block:
    wrapped = f"<!-- session:{session_id} -->\n\n{raw.strip()}"
    return parse_blocks(wrapped)[0]
