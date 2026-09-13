from unittest.mock import patch, MagicMock

from commands.base import CommandContext
from commands.provider import provider_command
from llm.ollama_provider import OllamaProvider
from llm.openai_provider import OpenAIProvider
from agent.memory import Memory


def _make_ctx():
    memory = Memory()
    provider = OllamaProvider(model="lfm2.5:8b", base_url="http://localhost:11434")
    return CommandContext(memory=memory, provider=provider)


def test_provider_command_switches_to_openai_and_calls_model_command():
    ctx = _make_ctx()

    fake_models_response = MagicMock()
    fake_models_response.json.return_value = {"data": [{"id": "gpt-4o"}]}

    with patch("builtins.input", side_effect=["2", "fake-api-key", "1"]), \
         patch("requests.get", return_value=fake_models_response):
        provider_command(ctx)

    assert isinstance(ctx.provider, OpenAIProvider)
    assert ctx.provider.api_key == "fake-api-key"


def test_provider_command_switches_to_ollama():
    ctx = _make_ctx()
    ctx.provider = OpenAIProvider(model="gpt-4o", base_url="https://api.openai.com/v1", api_key="x")

    with patch("builtins.input", side_effect=["1", "1"]), \
         patch("requests.get", return_value=MagicMock(json=lambda: {"models": []})):
        provider_command(ctx)

    assert isinstance(ctx.provider, OllamaProvider)


def test_provider_command_exit_leaves_provider_unchanged():
    ctx = _make_ctx()
    original_provider = ctx.provider

    with patch("builtins.input", side_effect=["3"]):
        provider_command(ctx)

    assert ctx.provider is original_provider


def test_provider_command_invalid_choice_leaves_provider_unchanged():
    ctx = _make_ctx()
    original_provider = ctx.provider

    with patch("builtins.input", side_effect=["99"]):
        provider_command(ctx)

    assert ctx.provider is original_provider
