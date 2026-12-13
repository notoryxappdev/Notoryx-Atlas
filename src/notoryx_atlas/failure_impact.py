"""Structural impact analysis for a hypothetical single-node outage."""
from __future__ import annotations
from dataclasses import dataclass
from itertools import combinations
from .models import Link, Node
from .topology import connected_components

@dataclass(frozen=True)
class NodeFailureImpact:
    node_id: str
    baseline_component_count: int
    post_failure_component_count: int
    separated_pair_count: int
    resulting_components: tuple[tuple[str, ...], ...]

def analyze_node_failure(nodes: list[Node], links: list[Link], failed_node_id: str) -> NodeFailureImpact:
    """Describe surviving-node fragmentation after removing one known node.

    separated_pair_count counts surviving pairs connected before the failure
    but disconnected after the hypothetical removal.
    """
    known = {node.node_id for node in nodes}
    if failed_node_id not in known:
        raise ValueError("failed_node_id must identify a known node")
    baseline = connected_components(nodes, links)
    remaining_nodes = [node for node in nodes if node.node_id != failed_node_id]
    remaining_links = [link for link in links if link.source != failed_node_id and link.target != failed_node_id]
    after = connected_components(remaining_nodes, remaining_links)
    after_by_node = {node_id: index for index, component in enumerate(after) for node_id in component}
    separated = 0
    for component in baseline:
        survivors = sorted(component - {failed_node_id})
        for left, right in combinations(survivors, 2):
            if after_by_node.get(left) != after_by_node.get(right):
                separated += 1
    return NodeFailureImpact(
        node_id=failed_node_id,
        baseline_component_count=len(baseline),
        post_failure_component_count=len(after),
        separated_pair_count=separated,
        resulting_components=tuple(sorted(tuple(sorted(component)) for component in after)),
    )
