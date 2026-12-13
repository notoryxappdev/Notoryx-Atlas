"""Vertex-disjoint path counts for structural mesh resilience."""
from __future__ import annotations

from collections import deque

from .models import Link, Node

_Vertex = tuple[str, str]


def node_disjoint_path_count(
    nodes: list[Node], links: list[Link], source: str, target: str
) -> int:
    """Return the maximum number of internally node-disjoint paths.

    The undirected topology is derived only from supplied links. Unknown
    endpoints and self-links are ignored; duplicate links do not add capacity.
    The source and target may be shared by all paths, while every other node
    can occur in at most one path. This is structural analysis, not RF
    prediction or a guarantee that paths are simultaneously usable.
    """
    known = {node.node_id for node in nodes}
    if source not in known or target not in known:
        raise ValueError("source and target must identify known nodes")
    if source == target:
        raise ValueError("source and target must be different nodes")

    edges = {
        tuple(sorted((link.source, link.target)))
        for link in links
        if link.source in known and link.target in known and link.source != link.target
    }
    capacity: dict[tuple[_Vertex, _Vertex], int] = {}

    def add_edge(start: _Vertex, end: _Vertex, amount: int) -> None:
        capacity[(start, end)] = capacity.get((start, end), 0) + amount
        capacity.setdefault((end, start), 0)

    infinity = len(known) + 1
    for node_id in known:
        add_edge((node_id, "in"), (node_id, "out"),
                 infinity if node_id in {source, target} else 1)
    for left, right in edges:
        add_edge((left, "out"), (right, "in"), 1)
        add_edge((right, "out"), (left, "in"), 1)

    start, finish = (source, "in"), (target, "out")
    flow = 0
    while True:
        parent: dict[_Vertex, _Vertex | None] = {start: None}
        queue = deque([start])
        while queue and finish not in parent:
            current = queue.popleft()
            for (u, v), remaining in capacity.items():
                if u == current and remaining > 0 and v not in parent:
                    parent[v] = current
                    queue.append(v)
                    if v == finish:
                        break
        if finish not in parent:
            return flow
        amount = infinity
        current = finish
        while parent[current] is not None:
            previous = parent[current]
            amount = min(amount, capacity[(previous, current)])
            current = previous
        current = finish
        while parent[current] is not None:
            previous = parent[current]
            capacity[(previous, current)] -= amount
            capacity[(current, previous)] = capacity.get((current, previous), 0) + amount
            current = previous
        flow += amount
