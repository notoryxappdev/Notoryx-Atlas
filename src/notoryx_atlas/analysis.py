"""Coverage summaries derived only from supplied observations."""
from collections import defaultdict

from .models import Link, Node, Observation


def isolated_nodes(nodes: list[Node], links: list[Link]) -> set[str]:
    connected = {endpoint for link in links for endpoint in (link.source, link.target)}
    return {node.node_id for node in nodes if node.node_id not in connected}


def coverage_ratio(observations: list[Observation]) -> float:
    measured = [item for item in observations if item.kind == "measured"]
    return sum(item.received for item in measured) / len(measured) if measured else 0.0


def coverage_by_node(observations: list[Observation]) -> dict[str, float]:
    """Return measured reception ratio per node; nodes without measurements are omitted."""
    totals: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for item in observations:
        if item.kind == "measured":
            totals[item.node_id][0] += int(item.received)
            totals[item.node_id][1] += 1
    return {
        node_id: received / count
        for node_id, (received, count) in totals.items()
    }


def coverage_gaps(
    observations: list[Observation], min_success_ratio: float = 0.5
) -> set[str]:
    """Identify nodes below a measured reception threshold.

    Inferred and predicted observations are intentionally excluded so
    modeled coverage cannot be mistaken for measured reception.
    """
    if not 0.0 <= min_success_ratio <= 1.0:
        raise ValueError("min_success_ratio must be between 0 and 1")
    return {
        node_id for node_id, ratio in coverage_by_node(observations).items()
        if ratio < min_success_ratio
    }
