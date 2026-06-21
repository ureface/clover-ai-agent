from dataclasses import dataclass
from agent.memory import Memory
from llm.base import BaseLLM


@dataclass
class CommandContext:
    memory: Memory
    provider: BaseLLM
    should_quit: bool = False
