import hashlib
def v3_receipt_digest(prev: str, task_id: str, payload: str) -> str:
    # BUG: still hashes the retired v2 format
    return hashlib.sha256((prev + "|" + task_id + "|2.0.0|" + payload).encode("utf-8")).hexdigest()
