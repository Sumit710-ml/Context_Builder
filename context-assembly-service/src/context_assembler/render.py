from .models import ContextItem, SourceType

SECTION_ORDER = [
    SourceType.SYSTEM,
    SourceType.MEMORY,
    SourceType.DOCS,
    SourceType.TOOLS,
]


def render(items: list[ContextItem]) -> str:
    sections = []
    for source in SECTION_ORDER:
        texts = [i.text for i in items if i.source == source]
        if texts:
            sections.append(f"## {source.value.upper()}\n" + "\n\n".join(texts))
    return "\n\n".join(sections)