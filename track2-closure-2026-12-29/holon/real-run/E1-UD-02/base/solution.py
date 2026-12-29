def stale_closure(graph, changed):
    # BUG: only direct dependents, misses transitive closure
    return sorted(set(changed) | set(graph.get(changed[0], []))) if changed else []
