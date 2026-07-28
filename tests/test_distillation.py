from agent.distillation import should_distill
import agent.distillation as distillation
from agent.memory import Memory
from llm.base import BaseLLM


def test_should_distill():
    history = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi"},
        {"role": "user", "content": "How are you?"},
    ]
    assert should_distill(history, 2)
    assert not should_distill(history, 3)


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


def test_run_distillation_writes_root(tmp_path, monkeypatch):
    root_path = tmp_path / "ROOT.md"
    monkeypatch.setattr(distillation.cfg, "ROOT_PATH", str(root_path))
    monkeypatch.setattr(distillation.cfg, "MIN_USER_MESSAGES", 1)

    memory = Memory(system_prompt="Base preamble")
    memory.create_session(name="test", model="fake", system_prompt="Base preamble")
    memory.add_message("user", "hello there")

    provider = FakeProvider("### Greeting\n\n- User said hello\n\nOpen: none yet")
    distillation.run_distillation(memory, provider)

    content = root_path.read_text()
    assert "Greeting" in content
    assert "User said hello" in content
    assert memory.distilled_count() == len(memory.get_history())


def test_run_distillation_upserts_on_second_call(tmp_path, monkeypatch):
    root_path = tmp_path / "ROOT.md"
    monkeypatch.setattr(distillation.cfg, "ROOT_PATH", str(root_path))
    monkeypatch.setattr(distillation.cfg, "MIN_USER_MESSAGES", 1)

    memory = Memory(system_prompt="Base preamble")
    memory.create_session(name="test", model="fake", system_prompt="Base preamble")
    memory.add_message("user", "first message")
    distillation.run_distillation(memory, FakeProvider("### First\n\n- fact one"))

    memory.add_message("user", "second message")
    distillation.run_distillation(memory, FakeProvider("### Updated\n\n- fact two"))

    content = root_path.read_text()
    assert content.count(memory.session["session_id"]) == 1
    assert "Updated" in content
    assert "fact two" in content
