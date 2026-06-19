from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Tool:
    name: str
    function: Callable
    description: str = ""
    params: dict = field(default_factory=dict)
