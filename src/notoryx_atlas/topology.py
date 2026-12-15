from .models import Link, Node


def _adjacency(nodes: list[Node], links: list[Link]) -> dict[str, set[str]]:
    node_ids = {node.node_id for node in nodes}
    graph: dict[str, set[str]] = {node_id: set() for node_id in node_ids}
    for link in links:
        if link.source in node_ids and link.target in node_ids:
            if link.source != link.target:
                graph[link.source].add(link.target)
                graph[link.target].add(link.source)
    return graph


def connected_components(nodes: list[Node], links: list[Link]) -> list[set[str]]:
    graph = _adjacency(nodes, links)
    remaining = set(graph)
    components = []
    while remaining:
        root = remaining.pop()
        component = {root}
        stack = [root]
        while stack:
            current = stack.pop()
            for neighbor in graph[current] & remaining:
                remaining.remove(neighbor)
                component.add(neighbor)
                stack.append(neighbor)
        components.append(component)
    return components


def critical_nodes(nodes: list[Node], links: list[Link]) -> set[str]:
    """Return articulation points whose removal increases component count.

    This identifies structural single points of failure in the observed,
    undirected topology. It does not model RF reachability or link direction.
    """
    graph = _adjacency(nodes, links)
    discovery: dict[str, int] = {}
    low: dict[str, int] = {}
    critical: set[str] = set()

    # An explicit stack: recursion would fail on meshes with long paths.
    for root in graph:
        if root in discovery:
            continue
        discovery[root] = low[root] = len(discovery)
        root_children = 0
        stack = [(root, None, iter(graph[root]))]
        while stack:
            current, parent, neighbors = stack[-1]
            for neighbor in neighbors:
                if neighbor not in discovery:
                    discovery[neighbor] = low[neighbor] = len(discovery)
                    stack.append((neighbor, current, iter(graph[neighbor])))
                    break
                if neighbor != parent:
                    low[current] = min(low[current], discovery[neighbor])
            else:
                stack.pop()
                if parent is None:
                    continue
                low[parent] = min(low[parent], low[current])
                if parent == root:
                    root_children += 1
                elif low[current] >= discovery[parent]:
                    critical.add(parent)
        if root_children > 1:
            critical.add(root)

    return critical
