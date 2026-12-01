from .models import SourceType

DEFAULT_SHARES = {
    SourceType.SYSTEM: 0.15,
    SourceType.MEMORY: 0.25,
    SourceType.DOCS: 0.45,
    SourceType.TOOLS: 0.15,
}


def split_budget(total: int, shares: dict | None = None) -> dict:
    shares = shares or DEFAULT_SHARES
    return {source: int(total * share) for source, share in shares.items()}