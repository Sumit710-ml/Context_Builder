from context_assembler.assembler import assemble
from context_assembler.models import ContextItem, SourceType
from context_assembler.tokens import count_tokens, truncate_to_tokens

LONG_TEXT = "alpha beta gamma delta " * 100


def test_truncate_to_tokens_respects_limit():
    out = truncate_to_tokens(LONG_TEXT, 50)
    assert count_tokens(out) <= 50
    assert len(out) < len(LONG_TEXT)


def test_short_text_is_unchanged():
    assert truncate_to_tokens("hello", 50) == "hello"


def test_oversized_item_is_dropped_by_default():
    item = ContextItem(SourceType.DOCS, LONG_TEXT)
    kept, dropped = assemble([item], total_budget=200)
    assert kept == []
    assert len(dropped) == 1


def test_oversized_item_is_shortened_when_enabled():
    item = ContextItem(SourceType.DOCS, LONG_TEXT)
    kept, dropped = assemble([item], total_budget=200, truncate=True)
    assert len(kept) == 1
    assert kept[0].tokens <= 200
    assert kept[0].metadata["truncated"] is True
    assert item.text == LONG_TEXT  # original untouched


def test_no_truncation_when_leftover_room_is_tiny():
    fits = ContextItem(SourceType.DOCS, "x", tokens=190)
    big = ContextItem(SourceType.DOCS, LONG_TEXT, score=0.1)
    kept, dropped = assemble([fits, big], total_budget=200, truncate=True)
    assert big in dropped