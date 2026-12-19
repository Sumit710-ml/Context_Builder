try:
    import tiktoken

    _encoder = tiktoken.get_encoding("cl100k_base")
except Exception:
    _encoder = None


def count_tokens(text: str) -> int:
    if not text:
        return 0
    if _encoder is not None:
        return len(_encoder.encode(text))
    return max(1, len(text) // 4)
def truncate_to_tokens(text: str, max_tokens: int) -> str:
    if max_tokens <= 0:
        return ""
    if count_tokens(text) <= max_tokens:
        return text
    if _encoder is not None:
        ids = _encoder.encode(text)[:max_tokens]
        out = _encoder.decode(ids)
        while ids and count_tokens(out) > max_tokens:
            ids = ids[:-1]
            out = _encoder.decode(ids)
        return out
    return text[: max_tokens * 4]