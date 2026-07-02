from agent.root_memory import Block, render_blocks, parse_blocks, render_root, parse_preamble


def test_round_trip():
    blocks = [
        Block(session_id="session1", title="title1", facts=["fact1", "fact2"], open_thread="open_thread1"),
        Block(session_id="session2", title="title2", facts=["fact3", "fact4"], open_thread="open_thread2"),
    ]

    rendered = render_blocks(blocks)
    parsed = parse_blocks(rendered)

    assert blocks == parsed

def test_round_root_trip():
    preamble = "Some preamble text."
    blocks = [
        Block(session_id="session1", title="title1", facts=["fact1", "fact2"], open_thread="open_thread1"),
        Block(session_id="session2", title="title2", facts=["fact3", "fact4"], open_thread="open_thread2"),
    ]

    rendered = render_root(preamble, blocks)

    assert parse_preamble(rendered) == preamble
    assert parse_blocks(rendered) == blocks
