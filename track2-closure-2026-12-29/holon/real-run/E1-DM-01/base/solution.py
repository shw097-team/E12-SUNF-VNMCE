import math
from collections import Counter

def cosine_bow(a, b):
    # BUG: divides by plain lengths, not L2 norms
    a, b = Counter(a), Counter(b)
    dot = sum(a[k] * b[k] for k in set(a) & set(b))
    return dot / (len(a) + len(b)) if a and b else 0.0

def cluster_count(edges, n):
    # BUG: assumes forest and ignores transitive closure/cycles
    return n - len(edges)
