import hashlib
from solution import v3_receipt_digest
CASES = [(f"prev{i}", f"T{i}", f"payload{i}") for i in range(20)]
CHECKS = [(f"case_{i}", (lambda p,t,x: lambda: None if v3_receipt_digest(p,t,x)==hashlib.sha256((p+"|"+t+"|3.0.0|"+x).encode("utf-8")).hexdigest() else (_ for _ in ()).throw(AssertionError(v3_receipt_digest(p,t,x))))(p,t,x)) for i,(p,t,x) in enumerate(CASES,1)]
