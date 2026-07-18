from tools.base import Tool


class ToolRegistry:
    def __init__(self):
        self._tools={}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        tool = self._tools.get(name)

        if not tool:
            raise ValueError(f"Tool '{name}' not found")

        return tool

    def list(self) -> list[Tool]:
        return list(self._tools.values())
