from collections import defaultdict

from dataclasses import replace
from .budget import split_budget,allocate
from .models import ContextItem
from .tokens import count_tokens,truncate_to_tokens

MIN_TRUNCATE_TOKENS = 20

def shorten(item: ContextItem, max_tokens: int) -> ContextItem:
    text = truncate_to_tokens(item.text, max_tokens)
    return replace(
        item,
        text=text,
        tokens=count_tokens(text),
        metadata={**item.metadata, "truncated": True},
    )

def select_items(items: list[ContextItem], budget: int,truncate:bool=False) -> tuple[list[ContextItem], list[ContextItem]]:
    for item in items:
        if item.tokens == 0:
            item.tokens = count_tokens(item.text)

    kept = []
    dropped = []
    used = 0

    for item in sorted(items, key=lambda i: i.score / max(i.tokens, 1), reverse=True):
        if used + item.tokens <= budget:
            kept.append(item)
            used += item.tokens
        else:
            dropped.append(item)
    if truncate:
        still_dropped = []
        for item in dropped:
                room = budget - used
                if room >= MIN_TRUNCATE_TOKENS:
                    shortened_item = shorten(item, room)
                    kept.append(shortened_item)
                    used += shortened_item.tokens
                else:
                    still_dropped.append(item)
        dropped = still_dropped
    return kept, dropped 
def assemble(items: list[ContextItem], total_budget: int) -> tuple[list[ContextItem], list[ContextItem]]:
    for item in items:
        if item.tokens == 0:
            item.tokens = count_tokens(item.text)

    groups = defaultdict(list)
    for item in items:
        groups[item.source].append(item)

    demands = {source: sum(i.tokens for i in group) for source, group in groups.items()}
    budgets = allocate(total_budget, demands)

    all_kept = []
    all_dropped = []

    for source, group in groups.items():
        kept, dropped = select_items(group, budgets.get(source, 0))
        all_kept.extend(kept)
        all_dropped.extend(dropped)

    return all_kept, all_dropped