from types import SimpleNamespace
from agent.memory import Memory
from commands import compress
from commands.base import CommandContext


def make_ctx(tmp_path, pairs):
    memory = Memory(system_prompt="base prompt")
    memory.sessions_path = tmp_path / "sessions"
    memory.create_session(name="t", system_prompt="base prompt", model="m")

    for i in range(pairs):
        memory.add_message("user", f"q{i}")
        memory.add_message("assistant", f"a{i}")

    return CommandContext(memory=memory, provider=None)


def patch_env(monkeypatch, tmp_path, distill_ok=True):
    root = tmp_path / "AGENT_MEMORY.md"
    calls = []

    def fake_distill(memory, provider):
        calls.append(1)
        if distill_ok:
            root.write_text("SUMMARY TEXT")
            memory.set_distilled_count(len(memory.get_history()))

    monkeypatch.setattr(compress, "run_distillation", fake_distill)
    monkeypatch.setattr(compress, "get_cfg", lambda: SimpleNamespace(ROOT_PATH=str(root)))
    return calls


def test_short_history_is_untouched(tmp_path, monkeypatch, capsys):
    calls = patch_env(monkeypatch, tmp_path)
    ctx = make_ctx(tmp_path, pairs=1)

    compress.compress_command(ctx)

    assert calls == []
    assert len(ctx.memory.history) == 3
    assert "Nothing to compress" in capsys.readouterr().out


def test_compress_trims_history_and_refreshes_system(tmp_path, monkeypatch):
    patch_env(monkeypatch, tmp_path)
    ctx = make_ctx(tmp_path, pairs=5)

    compress.compress_command(ctx)

    history = ctx.memory.history
    assert len(history) == compress.KEEP_LAST + 1
    assert history[0]["role"] == "system"
    assert "SUMMARY TEXT" in history[0]["content"]
    assert history[-1]["content"] == "a4"
    assert ctx.memory.distilled_count() == len(history)


def test_failed_distillation_leaves_history(tmp_path, monkeypatch, capsys):
    patch_env(monkeypatch, tmp_path, distill_ok=False)
    ctx = make_ctx(tmp_path, pairs=5)

    compress.compress_command(ctx)

    assert len(ctx.memory.history) == 11
    assert "Compression failed" in capsys.readouterr().out
