import os
os.system('stty -echoctl')

from agent.memory import Memory
from agent.loop import agent_loop
from commands.base import CommandContext
from tools.registry import ToolRegistry
from tools.shell import SHELL_TOOL
from tools.file_tool import CREATE_FILE_TOOL, READ_FILE_TOOL, EDIT_FILE_TOOL, DELETE_FILE_TOOL
from config.loader import load_config
from llm.ollama_provider import OllamaProvider

if __name__ == "__main__":
    model, base_url, api_key, system_prompt = load_config()
    memory = Memory(system_prompt=system_prompt)
    provider = OllamaProvider(model=model, base_url=base_url)
    registry = ToolRegistry()
    registry.register(SHELL_TOOL)
    registry.register(CREATE_FILE_TOOL)
    registry.register(READ_FILE_TOOL)
    registry.register(EDIT_FILE_TOOL)
    registry.register(DELETE_FILE_TOOL)
    ctx = CommandContext(memory=memory, provider=provider)
    agent_loop(ctx=ctx, memory=memory, registry=registry, provider=provider)
