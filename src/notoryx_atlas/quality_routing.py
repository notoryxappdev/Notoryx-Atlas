"""Quality-aware path selection over supplied undirected links."""
from __future__ import annotations
from dataclasses import dataclass
from heapq import heappop, heappush
from .models import Link, Node

@dataclass(frozen=True)
class QualityPath:
    node_ids: tuple[str, ...]
    total_cost: float

def best_quality_path(nodes: list[Node], links: list[Link], source: str, target: str, *, missing_quality_cost: float = 1.0) -> QualityPath | None:
    """Return the minimum-cost path, preferring higher supplied link quality.

    Each link costs 1 - quality. Missing values use missing_quality_cost.
    Parallel records use the lowest available cost. This ranks supplied data;
    it does not predict packet delivery.
    """
    if isinstance(missing_quality_cost, bool) or not isinstance(missing_quality_cost, (int, float)) or not 0 <= missing_quality_cost <= 1:
        raise ValueError("missing_quality_cost must be between 0 and 1")
    known = {node.node_id for node in nodes}
    if source not in known or target not in known:
        return None
    if source == target:
        return QualityPath((source,), 0.0)
    edge_costs: dict[tuple[str, str], float] = {}
    for link in links:
        if link.source not in known or link.target not in known or link.source == link.target:
            continue
        edge = tuple(sorted((link.source, link.target)))
        cost = missing_quality_cost if link.quality is None else 1.0 - link.quality
        edge_costs[edge] = min(edge_costs.get(edge, float("inf")), cost)
    neighbors: dict[str, list[tuple[str, float]]] = {node_id: [] for node_id in known}
    for (left, right), cost in edge_costs.items():
        neighbors[left].append((right, cost))
        neighbors[right].append((left, cost))
    for values in neighbors.values():
        values.sort()
    initial = (source,)
    best: dict[str, tuple[float, tuple[str, ...]]] = {source: (0.0, initial)}
    queue: list[tuple[float, tuple[str, ...], str]] = [(0.0, initial, source)]
    while queue:
        cost, path, current = heappop(queue)
        if best.get(current) != (cost, path):
            continue
        if current == target:
            return QualityPath(path, cost)
        for neighbor, edge_cost in neighbors[current]:
            if neighbor in path:
                continue
            candidate = (cost + edge_cost, path + (neighbor,))
            if neighbor not in best or candidate < best[neighbor]:
                best[neighbor] = candidate
                heappush(queue, (candidate[0], candidate[1], neighbor))
    return None
