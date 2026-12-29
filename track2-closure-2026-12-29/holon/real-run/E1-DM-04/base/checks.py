import hashlib
from solution import envelope_counts, envelope_digest
EC = [
    ([],0,0,0), (["a"],1,1,1), (["a","a"],2,1,1), (["a","b"],2,2,2), (["a","b","a"],3,2,2),
    (["x","y","z"],3,3,3), (["q","q","q"],3,1,1), (["a","b","c","c"],4,3,3), (["m","n","m","n"],4,2,2), (["z"],1,1,1),
]
CHECKS=[]
for i,(e,r,u,n) in enumerate(EC,1):
    CHECKS.append((f"counts_{i}", (lambda e,r,u,n: lambda: None if envelope_counts(e)=={"raw":r,"unique_quotes":u,"effective_n":n} else (_ for _ in ()).throw(AssertionError(envelope_counts(e))))(e,r,u,n)))
for i in range(10):
    sha = f"{i:064x}"[-64:]
    n = i+1
    exp = hashlib.sha256((sha + ":" + str(n)).encode("utf-8")).hexdigest()
    CHECKS.append((f"digest_{i+1}", (lambda sha,n,exp: lambda: None if envelope_digest(sha,n)==exp else (_ for _ in ()).throw(AssertionError(envelope_digest(sha,n))))(sha,n,exp)))
