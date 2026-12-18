from context_assembler.assembler import assemble
from context_assembler.models import ContextItem, SourceType


def make_item(tokens, score):
    return ContextItem(source=SourceType.DOCS, text="x", score=score, tokens=tokens)


def test_three_small_relevant_items_beat_one_big_item():
    big = make_item(300, 0.9)
    small = [make_item(100, 0.8) for _ in range(3)]
    kept, dropped = assemble([big] + small, total_budget=300)
    assert big in dropped
    assert len(kept) == 3


def test_zero_token_item_does_not_crash():
    item = ContextItem(source=SourceType.DOCS, text="", score=0.5)
    kept, dropped = assemble([item], total_budget=100)
    assert len(kept) == 1