"""Deterministic edge betweenness centrality for undirected topologies."""
from __future__ import annotations

from collections import deque

from .models import Link, Node


def edge_betweenness_centrality(
    nodes: list[Node], links: list[Link], *, normalized: bool = True
) -> dict[tuple[str, str], float]:
    """Calculate unweighted Brandes edge betweenness for unique undirected edges.

    Normalized scores divide by the number of unordered node pairs, yielding
    the conventional [0, 1] scale. Raw scores count shortest paths through
    each edge. Unknown endpoints and self-links are ignored.
    """
    if not isinstance(normalized, bool):
        raise ValueError("normalized must be a boolean")
    node_ids = sorted({node.node_id for node in nodes})
    known = set(node_ids)
    edges = sorted({
        tuple(sorted((link.source, link.target)))
        for link in links
        if link.source in known and link.target in known and link.source != link.target
    })
    adjacency = {node_id: set() for node_id in node_ids}
    for left, right in edges:
        adjacency[left].add(right)
        adjacency[right].add(left)
    centrality = {edge: 0.0 for edge in edges}

    for source in node_ids:
        stack: list[str] = []
        predecessors: dict[str, list[tuple[str, tuple[str, str]]]] = {
            node_id: [] for node_id in node_ids
        }
        paths = {node_id: 0.0 for node_id in node_ids}
        paths[source] = 1.0
        distance = {node_id: -1 for node_id in node_ids}
        distance[source] = 0
        queue = deque([source])
        while queue:
            current = queue.popleft()
            stack.append(current)
            for neighbor in sorted(adjacency[current]):
                if distance[neighbor] < 0:
                    distance[neighbor] = distance[current] + 1
                    queue.append(neighbor)
                if distance[neighbor] == distance[current] + 1:
                    paths[neighbor] += paths[current]
                    predecessors[neighbor].append((current, tuple(sorted((current, neighbor)))))

        dependency = {node_id: 0.0 for node_id in node_ids}
        while stack:
            target = stack.pop()
            for predecessor, edge in predecessors[target]:
                contribution = (paths[predecessor] / paths[target]) * (1.0 + dependency[target])
                centrality[edge] += contribution
                dependency[predecessor] += contribution

    for edge in centrality:
        centrality[edge] /= 2.0
    if normalized and len(node_ids) > 1:
        scale = 2.0 / (len(node_ids) * (len(node_ids) - 1))
        centrality = {edge: score * scale for edge, score in centrality.items()}
    return {edge: centrality[edge] for edge in edges}
