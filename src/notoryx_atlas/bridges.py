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

    discovery, low, found = {}, {}, []
    clock = 0

    def visit(current, parent_edge):
        nonlocal clock
        discovery[current] = low[current] = clock
        clock += 1
        for neighbor, edge_id in adjacency[current]:
            if edge_id == parent_edge:
                continue
            if neighbor not in discovery:
                visit(neighbor, edge_id)
                low[current] = min(low[current], low[neighbor])
                if low[neighbor] > discovery[current]:
                    found.append(tuple(sorted((current, neighbor))))
            else:
                low[current] = min(low[current], discovery[neighbor])

    for node_id in sorted(known):
        if node_id not in discovery:
            visit(node_id, None)
    return sorted(found)
