from dataclasses import dataclass, field
from enum import Enum


class SourceType(str, Enum):
    SYSTEM = "system"
    MEMORY = "memory"
    DOCS = "docs"
    TOOLS = "tools"


@dataclass
class ContextItem:
    source: SourceType
    text: str
    score: float = 1.0
    tokens: int = 0
    metadata: dict = field(default_factory=dict)