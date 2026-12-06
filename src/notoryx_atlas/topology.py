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
    parent: dict[str, str | None] = {}
    critical: set[str] = set()
    clock = 0

    def visit(node_id: str) -> None:
        nonlocal clock
        discovery[node_id] = low[node_id] = clock
        clock += 1
        children = 0

        for neighbor in graph[node_id]:
            if neighbor not in discovery:
                parent[neighbor] = node_id
                children += 1
                visit(neighbor)
                low[node_id] = min(low[node_id], low[neighbor])
                if parent.get(node_id) is None and children > 1:
                    critical.add(node_id)
                if parent.get(node_id) is not None and low[neighbor] >= discovery[node_id]:
                    critical.add(node_id)
            elif neighbor != parent.get(node_id):
                low[node_id] = min(low[node_id], discovery[neighbor])

    for node_id in graph:
        if node_id not in discovery:
            parent[node_id] = None
            visit(node_id)

    return critical
