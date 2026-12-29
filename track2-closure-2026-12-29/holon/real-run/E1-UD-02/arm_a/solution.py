def stale_closure(graph, changed):
    seen = set()
    stack = list(changed)
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(graph.get(node, ()))
    return sorted(seen)
