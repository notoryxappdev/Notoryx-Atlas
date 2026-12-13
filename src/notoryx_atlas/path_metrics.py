"""Network-wide shortest-path reachability and efficiency metrics."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from .models import Link, Node


@dataclass(frozen=True)
class PathMetrics:
    node_count: int
    component_count: int
    reachable_pair_count: int
    unreachable_pair_count: int
    average_shortest_path_length: float | None
    diameter: int | None
    global_efficiency: float


def network_path_metrics(nodes: list[Node], links: list[Link]) -> PathMetrics:
    """Summarize shortest-path distances across all unordered node pairs.

    Average path length and diameter use reachable pairs only. Global
    efficiency averages reciprocal shortest-path distance across all pairs,
    assigning zero contribution to disconnected pairs. The graph is
    undirected and unweighted; duplicate links do not add connectivity.
    """
    node_ids = sorted({node.node_id for node in nodes})
    known = set(node_ids)
    adjacency = {node_id: set() for node_id in node_ids}
    for link in links:
        if link.source in known and link.target in known and link.source != link.target:
            adjacency[link.source].add(link.target)
            adjacency[link.target].add(link.source)

    reachable_pairs = 0
    distance_sum = 0
    reciprocal_sum = 0.0
    diameter: int | None = None
    for index, source in enumerate(node_ids):
        distances = {source: 0}
        queue = deque([source])
        while queue:
            current = queue.popleft()
            for neighbor in sorted(adjacency[current]):
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)
        for target in node_ids[index + 1:]:
            distance = distances.get(target)
            if distance is None:
                continue
            reachable_pairs += 1
            distance_sum += distance
            reciprocal_sum += 1.0 / distance
            diameter = distance if diameter is None else max(diameter, distance)

    total_pairs = len(node_ids) * (len(node_ids) - 1) // 2
    return PathMetrics(
        node_count=len(node_ids),
        component_count=_component_count(node_ids, adjacency),
        reachable_pair_count=reachable_pairs,
        unreachable_pair_count=total_pairs - reachable_pairs,
        average_shortest_path_length=distance_sum / reachable_pairs if reachable_pairs else None,
        diameter=diameter,
        global_efficiency=reciprocal_sum / total_pairs if total_pairs else 0.0,
    )


def _component_count(node_ids: list[str], adjacency: dict[str, set[str]]) -> int:
    unseen = set(node_ids)
    count = 0
    while unseen:
        count += 1
        start = min(unseen)
        unseen.remove(start)
        queue = deque([start])
        while queue:
            current = queue.popleft()
            for neighbor in adjacency[current] & unseen:
                unseen.remove(neighbor)
                queue.append(neighbor)
    return count
