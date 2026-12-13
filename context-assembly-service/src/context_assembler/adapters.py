from .models import ContextItem, SourceType


def keyword_score(query: str, text: str) -> float:
    query_words = set(query.lower().split())
    if not query_words:
        return 0.0
    text_words = set(text.lower().split())
    return len(query_words & text_words) / len(query_words)


def build_items(source: SourceType, texts: list[str], query: str) -> list[ContextItem]:
    return [
        ContextItem(source=source, text=t, score=keyword_score(query, t))
        for t in texts
    ]