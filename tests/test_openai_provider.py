import json
import pytest
from unittest.mock import patch, MagicMock
from llm.openai_provider import OpenAIProvider


def test_openai_chat_parses_message():
    fake_response = MagicMock()
    fake_response.status_code = 200
    fake_response.json.return_value = {
        "choices": [{"message": {"role": "assistant", "content": "hi"}}],
        "usage": {"total_tokens": 42}
    }

    with patch("requests.post", return_value=fake_response):
        provider = OpenAIProvider(model="gpt-4o", base_url="https://api.openai.com/v1", api_key="fake")
        result = provider.chat([{"role": "user", "content": "hello"}])

    assert result == {"type": "message", "content": "hi", "token_count": 42}


def _make_provider():
    return OpenAIProvider(model="gpt-4o", base_url="https://api.openai.com/v1", api_key="fake")


def test_openai_chat_streaming_accumulates_content():
    lines = [
        b'data: {"choices":[{"delta":{"content":"Hel"}}]}',
        b'data: {"choices":[{"delta":{"content":"lo"}}]}',
        b'data: {"choices":[{"delta":{}}],"usage":{"total_tokens":7}}',
        b'data: [DONE]',
    ]

    fake_response = MagicMock()
    fake_response.status_code = 200
    fake_response.iter_lines.return_value = lines

    with patch("requests.post", return_value=fake_response):
        provider = _make_provider()
        result = provider.chat([{"role": "user", "content": "hi"}], stream=True)

    assert result == {"type": "message", "content": "Hello", "token_count": 7}


def test_openai_chat_streaming_merges_tool_call_fragments():
    lines = [
        b'data: {"choices":[{"delta":{"tool_calls":[{"function":{"name":"shell"}}]}}]}',
        b'data: {"choices":[{"delta":{"tool_calls":[{"function":{"arguments":"{\\"command\\""}}]}}]}',
        b'data: {"choices":[{"delta":{"tool_calls":[{"function":{"arguments":": \\"ls\\"}"}}]}}]}',
        b'data: [DONE]',
    ]

    fake_response = MagicMock()
    fake_response.status_code = 200
    fake_response.iter_lines.return_value = lines

    with patch("requests.post", return_value=fake_response):
        provider = _make_provider()
        result = provider.chat([{"role": "user", "content": "list files"}], stream=True)

    assert result == {"type": "tool_calls", "tool": "shell", "arguments": {"command": "ls"}}


def test_openai_chat_non_streaming_tool_call_parses_json_arguments():
    fake_response = MagicMock()
    fake_response.status_code = 200
    fake_response.json.return_value = {
        "choices": [{
            "message": {
                "role": "assistant",
                "content": None,
                "tool_calls": [{
                    "function": {
                        "name": "read_file",
                        "arguments": json.dumps({"path": "README.md"}),
                    }
                }]
            }
        }],
        "usage": {"total_tokens": 15},
    }

    with patch("requests.post", return_value=fake_response):
        provider = _make_provider()
        result = provider.chat([{"role": "user", "content": "read the readme"}])

    assert result == {"type": "tool_calls", "tool": "read_file", "arguments": {"path": "README.md"}}


def test_openai_chat_raises_on_error_status():
    fake_response = MagicMock()
    fake_response.status_code = 401
    fake_response.text = '{"error": {"message": "invalid api key"}}'

    with patch("requests.post", return_value=fake_response):
        provider = _make_provider()

        with pytest.raises(ValueError, match="OpenAI error"):
            provider.chat([{"role": "user", "content": "hi"}])


def test_openai_get_models_returns_ids():
    fake_response = MagicMock()
    fake_response.json.return_value = {
        "data": [{"id": "gpt-4o"}, {"id": "gpt-4o-mini"}]
    }

    with patch("requests.get", return_value=fake_response):
        provider = _make_provider()
        result = provider.get_models()

    assert result == ["gpt-4o", "gpt-4o-mini"]
