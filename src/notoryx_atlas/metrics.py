"""Deterministic structural metrics for an observed ATLAS topology."""
from __future__ import annotations

from dataclasses import dataclass

from .models import Link, Node
from .topology import connected_components, critical_nodes


@dataclass(frozen=True)
class NetworkSummary:
    node_count: int
    link_count: int
    component_count: int
    isolated_node_ids: tuple[str, ...]
    critical_node_ids: tuple[str, ...]
    density: float


def degree_by_node(nodes: list[Node], links: list[Link]) -> dict[str, int]:
    """Return unique-neighbor degree for each known node, including zeroes.

    Links with unknown endpoints and self-links are ignored, matching the
    topology helpers' treatment of malformed or incomplete input.
    """
    known = {node.node_id for node in nodes}
    neighbors = {node_id: set() for node_id in known}
    for link in links:
        if link.source in known and link.target in known and link.source != link.target:
            neighbors[link.source].add(link.target)
            neighbors[link.target].add(link.source)
    return {node_id: len(neighbors[node_id]) for node_id in sorted(neighbors)}


def network_summary(nodes: list[Node], links: list[Link]) -> NetworkSummary:
    """Summarize structural connectivity; this is not an RF coverage score."""
    degrees = degree_by_node(nodes, links)
    node_count = len(degrees)
    unique_edges = sum(degrees.values()) // 2
    possible_edges = node_count * (node_count - 1) // 2
    return NetworkSummary(
        node_count=node_count,
        link_count=unique_edges,
        component_count=len(connected_components(nodes, links)),
        isolated_node_ids=tuple(node_id for node_id, degree in degrees.items() if degree == 0),
        critical_node_ids=tuple(sorted(critical_nodes(nodes, links))),
        density=unique_edges / possible_edges if possible_edges else 0.0,
    )
