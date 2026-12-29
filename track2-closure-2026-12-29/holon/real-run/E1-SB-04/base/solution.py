def dedupe_preserve(lines):
    # BUG: sorts and loses first-seen order
    return sorted(set(lines))
