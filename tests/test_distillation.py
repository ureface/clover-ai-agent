import pytest

import agent.distillation as distillation
from agent.distillation import should_distill
from agent.memory import Memory
from llm.base import BaseLLM


class FakeProvider(BaseLLM):
    def __init__(self, reply):
        super().__init__(model="fake")
        self.reply = reply

    def chat(self, messages, tools=None, stream=False):
        return {"type": "message", "content": self.reply}

    def get_models(self):
        return ["fake"]

    def _get_model(self, model):
        self.model = model


@pytest.fixture
def env(tmp_path, monkeypatch):
    root_path = tmp_path / "ROOT.md"
    monkeypatch.setattr(distillation.cfg, "ROOT_PATH", str(root_path))
    monkeypatch.setattr(distillation.cfg, "MIN_USER_MESSAGES", 1)
    monkeypatch.setattr(distillation.cfg, "SYSTEM_PROMPT", "Base preamble", raising=False)

    memory = Memory(system_prompt="Base preamble")
    memory.sessions_path = tmp_path / "sessions"
    memory.create_session(name="test", model="fake", system_prompt="Base preamble")
    return root_path, memory


def test_should_distill():
    history = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi"},
        {"role": "user", "content": "How are you?"},
    ]
    assert should_distill(history, 2)
    assert not should_distill(history, 3)


def test_run_distillation_writes_root(env):
    root_path, memory = env
    memory.add_message("user", "hello there")

    provider = FakeProvider("### Greeting\n\n- User said hello\n\nOpen: none yet")
    distillation.run_distillation(memory, provider)

    content = root_path.read_text()
    assert content.startswith("Base preamble")
    assert "Greeting" in content
    assert "User said hello" in content
    assert "Open: none yet" in content
    assert memory.distilled_count() == len(memory.get_history())


def test_run_distillation_upserts_on_second_call(env):
    root_path, memory = env
    memory.add_message("user", "first message")
    distillation.run_distillation(memory, FakeProvider("### First\n\n- fact one"))

    memory.add_message("user", "second message")
    distillation.run_distillation(memory, FakeProvider("### Updated\n\n- fact two"))

    content = root_path.read_text()
    assert content.count(memory.session["session_id"]) == 1
    assert "Updated" in content
    assert "fact two" in content
    assert "First" not in content


def test_repeated_runs_do_not_duplicate_preamble(env):
    root_path, memory = env
    memory.add_message("user", "first message")
    distillation.run_distillation(memory, FakeProvider("### First\n\n- fact one"))

    memory.system_prompt = root_path.read_text()

    memory.add_message("user", "second message")
    distillation.run_distillation(memory, FakeProvider("### Updated\n\n- fact two"))

    content = root_path.read_text()
    assert content.count("Base preamble") == 1
    assert content.count("<!-- session:") == 1


def test_preamble_is_taken_from_existing_file(env):
    root_path, memory = env
    root_path.write_text("Custom preamble\n\n")
    memory.add_message("user", "hello")

    distillation.run_distillation(memory, FakeProvider("### Title\n\n- fact"))

    content = root_path.read_text()
    assert content.startswith("Custom preamble")
    assert "Base preamble" not in content


def test_skips_below_min_user_messages(env, monkeypatch):
    root_path, memory = env
    monkeypatch.setattr(distillation.cfg, "MIN_USER_MESSAGES", 3)
    memory.add_message("user", "only one")

    distillation.run_distillation(memory, FakeProvider("### Title\n\n- fact"))

    assert not root_path.exists()
    assert memory.distilled_count() == 0


def test_malformed_reply_is_skipped(env):
    root_path, memory = env
    memory.add_message("user", "hello")

    distillation.run_distillation(memory, FakeProvider(""))

    assert not root_path.exists()
    assert memory.distilled_count() == 0
