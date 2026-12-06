"""Bridge-link detection for supplied undirected mesh topology."""
from __future__ import annotations
from .models import Link, Node

def bridge_links(nodes: list[Node], links: list[Link]) -> list[tuple[str, str]]:
    """Return links whose removal increases connected-component count."""
    known = {n.node_id for n in nodes}
    adjacency = {n: [] for n in known}
    for link in links:
        a, b = link.source, link.target
        if a in known and b in known and a != b:
            edge_id = sum(len(v) for v in adjacency.values()) // 2
            # Use a unique edge index so parallel links are handled correctly.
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
    edges = []
    # Build the adjacency after initializing the edge registry.
    adjacency = {n.node_id: [] for n in nodes}
    known = set(adjacency)
    for link in links:
        a, b = link.source, link.target
        if a in known and b in known and a != b:
            edge_id = len(edges)
            edges.append((a, b))
            adjacency[a].append((b, edge_id))
            adjacency[b].append((a, edge_id))
    for node_id in sorted(known):
        if node_id not in discovery:
            visit(node_id, None)
    return sorted(found)
