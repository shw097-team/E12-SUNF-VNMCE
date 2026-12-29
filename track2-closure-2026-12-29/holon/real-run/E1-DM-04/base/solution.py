import hashlib
def envelope_counts(entries):
    # BUG: raw loses duplicate items
    return {"raw": len(set(entries)), "unique_quotes": len(set(entries)), "effective_n": len(set(entries))}
def envelope_digest(manifest_sha, item_count):
    # BUG: wrong separator and off-by-one
    return hashlib.sha256((manifest_sha + "/" + str(item_count + 1)).encode("utf-8")).hexdigest()
