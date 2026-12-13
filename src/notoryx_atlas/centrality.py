"""Deterministic node betweenness centrality for undirected topologies."""
from __future__ import annotations

from collections import deque

from .models import Link, Node


def node_betweenness_centrality(
    nodes: list[Node], links: list[Link], *, normalized: bool = True
) -> dict[str, float]:
    """Calculate unweighted Brandes betweenness for every known node.

    Only unique undirected edges with known endpoints are considered.
    Normalized scores use the conventional [0, 1] scale for undirected
    graphs; graphs with fewer than three nodes receive all-zero scores.
    This measures structural brokerage, not RF quality or traffic volume.
    """
    if not isinstance(normalized, bool):
        raise ValueError("normalized must be a boolean")
    node_ids = sorted({node.node_id for node in nodes})
    adjacency = {node_id: set() for node_id in node_ids}
    known = set(node_ids)
    for link in links:
        if link.source in known and link.target in known and link.source != link.target:
            adjacency[link.source].add(link.target)
            adjacency[link.target].add(link.source)

    centrality = {node_id: 0.0 for node_id in node_ids}
    for source in node_ids:
        stack: list[str] = []
        predecessors = {node_id: [] for node_id in node_ids}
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
                    predecessors[neighbor].append(current)

        dependency = {node_id: 0.0 for node_id in node_ids}
        while stack:
            target = stack.pop()
            for predecessor in predecessors[target]:
                dependency[predecessor] += (
                    paths[predecessor] / paths[target]
                ) * (1.0 + dependency[target])
            if target != source:
                centrality[target] += dependency[target]

    for node_id in centrality:
        centrality[node_id] /= 2.0
    if normalized and len(node_ids) > 2:
        scale = 2.0 / ((len(node_ids) - 1) * (len(node_ids) - 2))
        centrality = {node_id: score * scale for node_id, score in centrality.items()}
    return {node_id: centrality[node_id] for node_id in node_ids}
