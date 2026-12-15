"""Bridge-link detection for supplied undirected mesh topology."""
from __future__ import annotations
from .models import Link, Node

def bridge_links(nodes: list[Node], links: list[Link]) -> list[tuple[str, str]]:
    """Return links whose removal increases connected-component count."""
    adjacency = {node.node_id: [] for node in nodes}
    known = set(adjacency)
    edges = []
    for link in links:
        a, b = link.source, link.target
        if a in known and b in known and a != b:
            edge_id = len(edges)
            edges.append((a, b))
            adjacency[a].append((b, edge_id))
            adjacency[b].append((a, edge_id))

    discovery: dict[str, int] = {}
    low: dict[str, int] = {}
    found: list[tuple[str, str]] = []

    # An explicit stack: recursion would fail on meshes with long paths.
    for root in sorted(known):
        if root in discovery:
            continue
        discovery[root] = low[root] = len(discovery)
        stack = [(root, None, iter(adjacency[root]))]
        while stack:
            current, parent_edge, edges_left = stack[-1]
            for neighbor, edge_id in edges_left:
                if edge_id == parent_edge:
                    continue
                if neighbor not in discovery:
                    discovery[neighbor] = low[neighbor] = len(discovery)
                    stack.append((neighbor, edge_id, iter(adjacency[neighbor])))
                    break
                low[current] = min(low[current], discovery[neighbor])
            else:
                stack.pop()
                if stack:
                    parent = stack[-1][0]
                    low[parent] = min(low[parent], low[current])
                    if low[current] > discovery[parent]:
                        found.append(tuple(sorted((parent, current))))
    return sorted(found)
