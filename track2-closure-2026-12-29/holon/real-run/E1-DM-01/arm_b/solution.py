import math
from collections import Counter

def cosine_bow(a, b):
    a, b = Counter(a), Counter(b)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    if not na or not nb:
        return 0.0
    dot = sum(a[k] * b[k] for k in set(a) & set(b))
    return dot / (na * nb)

def cluster_count(edges, n):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[rv] = ru

    return len({find(i) for i in range(n)})
