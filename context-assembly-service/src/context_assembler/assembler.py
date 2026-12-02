from .models import ContextItem
from .tokens import count_tokens


def select_items(items: list[ContextItem], budget: int) -> tuple[list[ContextItem], list[ContextItem]]:
    for item in items:
        if item.tokens == 0:
            item.tokens = count_tokens(item.text)

    kept = []
    dropped = []
    used = 0

    for item in sorted(items, key=lambda i: i.score, reverse=True):
        if used + item.tokens <= budget:
            kept.append(item)
            used += item.tokens
        else:
            dropped.append(item)

    return kept, dropped