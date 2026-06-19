import os
os.system('stty -echoctl')

from agent.memory import Memory
from agent.loop import agent_loop
from tools.registry import ToolRegistry
from tools.shell import SHELL_TOOL
from config.loader import load_config
from llm.ollama_provider import OllamaProvider

if __name__ == "__main__":
    model, base_url, system_prompt = load_config()
    memory = Memory(system_prompt=system_prompt)
    provider = OllamaProvider(model=model, base_url=base_url)
    registry = ToolRegistry()
    registry.register(SHELL_TOOL)
    agent_loop(provider=provider, memory=memory, registry=registry)
