from .models import ContextItem


def _row(item: ContextItem, status: str, reason: str) -> dict:
    return {
        "source": item.source.value,
        "preview": item.text[:40],
        "score": round(item.score, 2),
        "tokens": item.tokens,
        "status": status,
        "reason": reason,
    }


def build_decisions(kept: list[ContextItem], dropped: list[ContextItem]) -> list[dict]:
    rows = []
    for item in kept:
        if item.metadata.get("truncated"):
            rows.append(_row(item, "truncated", "shortened to fit the leftover room"))
        else:
            rows.append(_row(item, "kept", "fits within its source budget"))
    for item in dropped:
        if item.score == 0:
            rows.append(_row(item, "dropped", "score is 0, so it ranked last"))
        else:
            rows.append(_row(item, "dropped", "did not fit within its source budget"))
    return rows