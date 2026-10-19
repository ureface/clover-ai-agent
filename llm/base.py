from abc import ABC, abstractmethod
from typing import Optional


class BaseLLM(ABC):
    def __init__(self, model: str):
        self.model = model

    def supports_tools(self) -> bool:
        return True

    @abstractmethod
    def chat(self, messages: list, tools: Optional[list] = None, stream: bool = False) -> dict:
        pass

    @abstractmethod
    def get_models(self) -> list:
        pass

    @abstractmethod
    def _get_model(self, model: str):
        pass
