import math
from collections import Counter
from solution import cosine_bow, cluster_count

def cos(a, b):
    a, b = Counter(a), Counter(b)
    na = math.sqrt(sum(v*v for v in a.values())); nb = math.sqrt(sum(v*v for v in b.values()))
    if not na or not nb: return 0.0
    return sum(a[k]*b[k] for k in set(a) & set(b)) / (na*nb)

COS_CASES = [([1,1],[1,1]), ([1,0],[0,1]), ([1,2],[2,4]), ([1,2,3],[1,2,4]), ([0],[]), ([1,1,1],[1,1,1]),
             ([1,1,1],[1,1,0]), ([2,0],[0,3]), ([1,2],[1,2]), ([2,2,2],[2,2,2])]
CLUSTER_CASES = [
    ([(0,1)], 3), ([(0,1),(1,2)], 3), ([(0,1),(0,1)], 3), ([(0,1),(1,2),(2,0)], 3),
    ([], 3), ([(0,1),(2,3)], 4), ([(0,1),(1,2),(3,4)], 5), ([(0,1),(1,2),(2,3),(4,5)], 6),
    ([(0,2),(1,2),(2,3)], 4), ([(0,1),(2,3),(3,4),(4,2)], 5),
]
CHECKS = []
for i, (a,b) in enumerate(COS_CASES, 1):
    CHECKS.append((f"cos_{i}", (lambda a,b: lambda: None if abs(cosine_bow(a,b)-cos(a,b)) < 1e-9 else (_ for _ in ()).throw(AssertionError(cosine_bow(a,b))))(a,b)))
for i, (e,n) in enumerate(CLUSTER_CASES, 1):
    par=list(range(n))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for x,y in e:
        rx,ry=f(x),f(y)
        if rx!=ry: par[ry]=rx
    exp=len({f(i) for i in range(n)})
    CHECKS.append((f"cluster_{i}", (lambda e,n,exp: lambda: None if cluster_count(e,n)==exp else (_ for _ in ()).throw(AssertionError(cluster_count(e,n))))(e,n,exp)))
