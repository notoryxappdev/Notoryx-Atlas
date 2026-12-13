"""Detect long gaps between consecutive measured observations per node."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import timezone
from .history import _parse_timestamp
from .models import Observation

@dataclass(frozen=True)
class ObservationGap:
    node_id: str
    previous_at: str
    next_at: str
    gap_seconds: float

def observation_gaps(observations: list[Observation], *, minimum_gap_seconds: float) -> list[ObservationGap]:
    """Return consecutive measured-observation gaps at or above a threshold.

    Inferred and predicted observations are excluded. Timestamps are compared
    in UTC; output is sorted by node ID and then gap start.
    """
    if isinstance(minimum_gap_seconds, bool) or not isinstance(minimum_gap_seconds, (int, float)) or minimum_gap_seconds <= 0:
        raise ValueError("minimum_gap_seconds must be a positive number")
    by_node: dict[str, list] = {}
    for item in observations:
        if item.kind == "measured":
            by_node.setdefault(item.node_id, []).append(_parse_timestamp(item.observed_at))
    result = []
    for node_id, timestamps in by_node.items():
        ordered = sorted(timestamps)
        for previous, following in zip(ordered, ordered[1:]):
            gap = (following - previous).total_seconds()
            if gap >= minimum_gap_seconds:
                previous_at = previous.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
                next_at = following.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
                result.append(ObservationGap(node_id, previous_at, next_at, gap))
    return sorted(result, key=lambda item: (item.node_id, item.previous_at, item.next_at))
