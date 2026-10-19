import requests
from typing import List, Dict, Any, Optional
from llm.base import BaseLLM
import json


class OllamaProvider(BaseLLM):
    def __init__(self, model: str, base_url: str):
        super().__init__(model)
        self.base_url = base_url
        self._tools_ok = None

    def chat(self, messages: List[Dict[str, Any]], tools: Optional[list] = None, stream: bool = False) -> dict:
        try:
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": stream,
            }

            if tools:
                payload["tools"] = tools

            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                stream=stream
            )
            full = ""
            token_count = 0

            for line in response.iter_lines():
                if line:
                    chunk = json.loads(line)

                    if "error" in chunk:
                        raise ValueError(f"Ollama error: {chunk['error']}")
                    message = chunk["message"]

                    if message.get("tool_calls"):
                        tool_call = message["tool_calls"][0]["function"]
                        return {"type": "tool_calls", "tool": tool_call["name"], "arguments": tool_call["arguments"]}

                    message = message.get("content","")

                    if stream:
                        print(message, end="", flush=True)

                    full += message

                    if chunk.get("done"):
                        token_count = chunk.get("prompt_eval_count", 0) + chunk.get("eval_count", 0)
                        break

            if stream:
                print()
            return {"type": "message", "content": full, "token_count": token_count}

        except requests.exceptions.ConnectionError:
            raise ConnectionError("Response not received from server")

    def get_models(self):
        try:
            response = requests.get(
                f"{self.base_url}/api/tags"
            ).json()
            return [model['name'] for model in response['models']]
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Response not received from server")

    def _get_model(self, model: str):
        self.model = model
        self._tools_ok = None

    def supports_tools(self) -> bool:
        if self._tools_ok is None:
            try:
                response = requests.post(f"{self.base_url}/api/show", json={"model": self.model})
            except requests.exceptions.ConnectionError:
                raise ConnectionError("Response not received from server")

            self._tools_ok = "tools" in response.json().get("capabilities", [])

        return self._tools_ok
