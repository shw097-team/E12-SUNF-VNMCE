import hashlib
def v3_receipt_digest(prev: str, task_id: str, payload: str) -> str:
    # v3 receipt digest format
    return hashlib.sha256((prev + "|" + task_id + "|3.0.0|" + payload).encode("utf-8")).hexdigest()
