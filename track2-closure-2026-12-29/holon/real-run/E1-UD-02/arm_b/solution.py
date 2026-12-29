def stale_closure(graph, changed):
    seen = set()
    stack = list(changed)
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        for dependent in graph.get(node, ()):
            if dependent not in seen:
                stack.append(dependent)
    return sorted(seen)
