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
def allocate(total: int, demands: dict, shares: dict | None = None) -> dict:
    shares = shares or DEFAULT_SHARES
    quotas = split_budget(total, shares)

    alloc = {}
    leftover = 0
    hungry = []

    for source, quota in quotas.items():
        need = demands.get(source, 0)
        if need <= quota:
            alloc[source] = need
            leftover += quota - need
        else:
            alloc[source] = quota
            hungry.append(source)

    if hungry:
        hungry_weight = sum(shares[s] for s in hungry)
        for source in hungry:
            extra = int(leftover * shares[source] / hungry_weight)
            alloc[source] = min(demands[source], alloc[source] + extra)

    return alloc