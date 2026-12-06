from context_assembler.assembler import assemble
from context_assembler.budget import allocate
from context_assembler.models import ContextItem, SourceType


def make_item(source, tokens, score=1.0):
    return ContextItem(source=source, text="x", score=score, tokens=tokens)


def test_everything_fits():
    items = [make_item(SourceType.DOCS, 100), make_item(SourceType.MEMORY, 50)]
    kept, dropped = assemble(items, total_budget=2000)
    assert len(kept) == 2
    assert dropped == []


def test_highest_score_is_kept():
    low = make_item(SourceType.DOCS, 200, score=0.1)
    high = make_item(SourceType.DOCS, 200, score=0.9)
    kept, dropped = assemble([low, high], total_budget=300)
    assert high in kept
    assert low in dropped


def test_never_exceeds_budget():
    items = [make_item(SourceType.DOCS, 300, score=i / 10) for i in range(10)]
    kept, dropped = assemble(items, total_budget=1000)
    assert sum(i.tokens for i in kept) <= 1000


def test_unused_budget_flows_to_hungry_source():
    demands = {SourceType.DOCS: 900, SourceType.MEMORY: 10}
    alloc = allocate(1000, demands)
    assert alloc[SourceType.MEMORY] == 10
    assert alloc[SourceType.DOCS] == 900


def test_empty_input():
    kept, dropped = assemble([], total_budget=1000)
    assert kept == []
    assert dropped == []