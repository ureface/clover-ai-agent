from dataclasses import dataclass
import re


@dataclass
class Block:
     session_id: str
     title: str
     facts: list[str]
     open_thread: str | None = None

def render_blocks(blocks: list[Block]) -> str:
    return "\n".join([_render_block(block) for block in blocks])

def _render_block(block: Block) -> str:
    marker = f"<!-- session:{block.session_id} -->"
    header = f"### {block.title}"
    parts = [marker, header, _render_facts(block.facts)]
    if block.open_thread:
        parts.append(f"Open: {block.open_thread}")
    return "\n\n".join(parts)

def _render_facts(facts: list[str]) -> str:
    return "\n".join(f"- {fact}" for fact in facts)

def parse_blocks(text: str) -> list[Block]:
    parts = re.split(r'(<!-- session:(\w+) -->)', text)
    blocks = []

    for i in range(1, len(parts), 3):
        session_id = parts[i + 1]
        content = parts[i + 2].strip()

        pieces = content.split("\n\n")
        title = pieces[0].strip().removeprefix("### ")
        facts = pieces[1].strip()
        open_thread = pieces[2].strip().removeprefix("Open: ") if len(pieces) > 2 else None

        blocks.append(
            Block(
                session_id=session_id,
                title=title,
                facts=_parse_facts(facts),
                open_thread=open_thread
            )
        )

    return blocks

def update_blocks(blocks: list[Block], new_block: Block, max_size: int) -> list[Block]:
    idx = next((i for i, b in enumerate(blocks) if b.session_id == new_block.session_id),
        None,
    )

    if idx is None:
        updated = blocks + [new_block]
    else:
        updated = blocks[:idx] + [new_block] + blocks[idx + 1:]

    if len(updated) > max_size:
        updated = updated[-max_size:]

    return updated

def parse_preamble(text: str) -> str:
    parts = re.split(r'(<!-- session:(\w+) -->)', text)
    return parts[0].strip()

def render_root(preamble, blocks) -> str:
    return preamble + "\n\n" + render_blocks(blocks)

def _parse_facts(text: str) -> list[str]:
    return [fact.strip().removeprefix("- ") for fact in text.split("\n") if fact.strip()]
