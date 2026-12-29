import hashlib
def chain_digest(prev: str, payload: str) -> str:
    # BUG: omits prior digest, breaking the hash chain
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
