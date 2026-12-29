def normalize_quote(s: str) -> str:
    # BUG: destroys verbatim case and internal whitespace
    return " ".join(s.split()).lower()
