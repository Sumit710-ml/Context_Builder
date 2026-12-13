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
