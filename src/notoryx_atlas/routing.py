"""Unweighted route discovery over the observed undirected topology."""
from __future__ import annotations

from collections import deque

from .models import Link, Node


def shortest_path(
    nodes: list[Node], links: list[Link], source: str, target: str
) -> list[str] | None:
    """Return a deterministic minimum-hop path, or None when disconnected.

    Only supplied nodes and links are considered. Links are treated as
    undirected; unknown endpoints and self-links are ignored. This is a
    topological path, not a prediction that RF packets can traverse it.
    """
    known = {node.node_id for node in nodes}
    if source not in known or target not in known:
        return None
    if source == target:
        return [source]

    neighbors = {node_id: set() for node_id in known}
    for link in links:
        if link.source in known and link.target in known and link.source != link.target:
            neighbors[link.source].add(link.target)
            neighbors[link.target].add(link.source)

    queue = deque([source])
    previous: dict[str, str | None] = {source: None}
    while queue:
        current = queue.popleft()
        for neighbor in sorted(neighbors[current]):
            if neighbor in previous:
                continue
            previous[neighbor] = current
            if neighbor == target:
                path = [target]
                while previous[path[-1]] is not None:
                    path.append(previous[path[-1]])
                return list(reversed(path))
            queue.append(neighbor)
    return None
