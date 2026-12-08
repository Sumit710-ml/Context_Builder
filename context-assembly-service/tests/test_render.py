from context_assembler.models import ContextItem, SourceType
from context_assembler.render import render


def test_sections_follow_fixed_order():
    items = [
        ContextItem(SourceType.DOCS, "doc text"),
        ContextItem(SourceType.MEMORY, "user likes python"),
    ]
    out = render(items)
    assert out.index("## MEMORY") < out.index("## DOCS")


def test_empty_sources_are_skipped():
    out = render([ContextItem(SourceType.DOCS, "doc text")])
    assert "## MEMORY" not in out
    assert "## DOCS" in out


def test_empty_input_gives_empty_string():
    assert render([]) == ""