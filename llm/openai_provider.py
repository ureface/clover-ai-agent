import json
import requests
from typing import List, Dict, Any, Optional
from llm.base import BaseLLM


class OpenAIProvider(BaseLLM):
    def __init__(self, model: str, base_url: str, api_key: str):
        super().__init__(model)
        self.base_url = base_url
        self.api_key = api_key

    def chat(self, messages: List[Dict[str, Any]], tools: Optional[list] = None, stream: bool = False) -> dict:
        try:
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": stream,
            }

            if tools:
                payload["tools"] = tools

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }

            response = requests.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers=headers,
                stream=stream
            )

            if response.status_code != 200:
                raise ValueError(f"OpenAI error: {response.text}")

            if not stream:
                data = response.json()
                choice = data["choices"][0]
                message = choice["message"]

                if message.get("tool_calls"):
                    call = message["tool_calls"][0]["function"]
                    return {"type": "tool_calls", "tool": call["name"], "arguments": json.loads(call["arguments"])}

                return {
                    "type": "message",
                    "content": message.get("content", ""),
                    "token_count": data.get("usage", {}).get("total_tokens", 0)
                }

            full = ""
            token_count = 0
            tool_call_name = None
            tool_call_args = ""

            for line in response.iter_lines():
                if not line:
                    continue

                line = line.decode("utf-8")

                if not line.startswith("data: "):
                    continue

                payload_str = line[len("data: "):]

                if payload_str == "[DONE]":
                    break

                chunk = json.loads(payload_str)
                delta = chunk["choices"][0]["delta"]

                if delta.get("tool_calls"):
                    tc = delta["tool_calls"][0]
                    if tc["function"].get("name"):
                        tool_call_name = tc["function"]["name"]
                    if tc["function"].get("arguments"):
                        tool_call_args += tc["function"]["arguments"]
                    continue

                content = delta.get("content", "")

                if content:
                    print(content, end="", flush=True)
                    full += content

                if chunk.get("usage"):
                    token_count = chunk["usage"].get("total_tokens", 0)

            print()

            if tool_call_name:
                return {"type": "tool_calls", "tool": tool_call_name, "arguments": json.loads(tool_call_args)}

            return {"type": "message", "content": full, "token_count": token_count}

        except requests.exceptions.ConnectionError:
            raise ConnectionError("Response not received from server")

    def get_models(self):
        try:
            headers = {"Authorization": f"Bearer {self.api_key}"}
            response = requests.get(f"{self.base_url}/models", headers=headers).json()
            return [model["id"] for model in response["data"]]
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Response not received from server")

    def _get_model(self, model: str):
        self.model = model
