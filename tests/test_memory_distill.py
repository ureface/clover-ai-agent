import agent
from agent.memory import Memory


def test_distilled_count_returns_stored_value():
    memory = Memory()
    memory.session = {"distilled_count": 3}

    assert memory.distilled_count() == 3

def test_distilled_count_defaults_when_missing():
    memory = Memory()
    memory.session = {}

    assert memory.distilled_count() == 0

def test_set_distilled_count():
    memory = Memory()
    memory.set_distilled_count(5)
    assert memory.distilled_count() == 5

def test_get_new_messages():
    memory = Memory()
    memory.history = [{"role": "system", "content": "test"}] * 10
    new_messages = memory.get_new_messages(5)
    assert len(new_messages) == 5
    assert new_messages[0]["role"] == "system"
    assert new_messages[0]["content"] == "test"
