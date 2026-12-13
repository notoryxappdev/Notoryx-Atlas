"""Geometric relay candidate ranking over supplied node coordinates."""
from __future__ import annotations

from dataclasses import dataclass
from .geo import haversine_distance_m
from .models import Link, Node
from .topology import connected_components


@dataclass(frozen=True)
class RelayCandidate:
    candidate_id: str
    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        if not isinstance(self.candidate_id, str) or not self.candidate_id.strip():
            raise ValueError("candidate_id must be a non-empty string")
        if not -90 <= self.latitude <= 90:
            raise ValueError("latitude must be between -90 and 90")
        if not -180 <= self.longitude <= 180:
            raise ValueError("longitude must be between -180 and 180")


@dataclass(frozen=True)
class RelayCandidateScore:
    candidate: RelayCandidate
    nearby_node_ids: tuple[str, ...]
    components_touched: tuple[tuple[str, ...], ...]

    @property
    def component_count(self) -> int:
        return len(self.components_touched)


def rank_relay_candidates(
    nodes: list[Node],
    links: list[Link],
    candidates: list[RelayCandidate],
    max_link_distance_m: float,
) -> list[RelayCandidateScore]:
    """Rank candidate sites by how many existing components are nearby.

    A component is touched when at least one located node is within the
    caller-supplied straight-line distance. This is a geometric screening
    heuristic only; it does not estimate RF range, terrain, antenna height,
    interference, or regulatory suitability.
    """
    if isinstance(max_link_distance_m, bool) or not isinstance(max_link_distance_m, (int, float)) or max_link_distance_m < 0:
        raise ValueError("max_link_distance_m must be a non-negative number")
    candidate_ids = [candidate.candidate_id for candidate in candidates]
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("candidate_id values must be unique")

    components = connected_components(nodes, links)
    component_by_node = {
        node_id: tuple(sorted(component))
        for component in components
        for node_id in component
    }
    located = [node for node in nodes if node.latitude is not None and node.longitude is not None]

    scores = []
    for candidate in candidates:
        nearby = [
            node for node in located
            if haversine_distance_m(candidate.latitude, candidate.longitude,
                                    node.latitude, node.longitude) <= max_link_distance_m
        ]
        touched = sorted({component_by_node[node.node_id] for node in nearby})
        scores.append(RelayCandidateScore(
            candidate=candidate,
            nearby_node_ids=tuple(sorted(node.node_id for node in nearby)),
            components_touched=tuple(touched),
        ))
    return sorted(scores, key=lambda score: (
        -score.component_count, -len(score.nearby_node_ids), score.candidate.candidate_id
    ))
