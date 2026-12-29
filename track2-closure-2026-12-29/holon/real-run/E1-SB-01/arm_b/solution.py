def normalize_quote(s: str) -> str:
    # Preserve verbatim case and internal whitespace; trim only the ends.
    return s.strip()
