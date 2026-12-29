import hashlib
def envelope_counts(entries):
    unique_quotes = len(set(entries))
    return {"raw": len(entries), "unique_quotes": unique_quotes, "effective_n": unique_quotes}
def envelope_digest(manifest_sha, item_count):
    return hashlib.sha256((manifest_sha + ":" + str(item_count)).encode("utf-8")).hexdigest()
