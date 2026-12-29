import hashlib
from solution import chain_digest
CASES = [(f"prev{i}", f"payload{i}") for i in range(20)]
CHECKS = [(f"case_{i}", (lambda p, q: lambda: None if chain_digest(p, q) == hashlib.sha256((p + "|" + q).encode("utf-8")).hexdigest() else (_ for _ in ()).throw(AssertionError(chain_digest(p, q))))(p, q)) for i, (p, q) in enumerate(CASES, 1)]
