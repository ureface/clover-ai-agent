from agent.distillation import should_distill


def test_should_distill():
    history = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi"},
        {"role": "user", "content": "How are you?"},
    ]
    assert should_distill(history, 2)
    assert not should_distill(history, 3)
