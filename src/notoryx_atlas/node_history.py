"""Per-node time-bucketed measured coverage history."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import floor

from .history import _parse_timestamp
from .models import Observation


@dataclass(frozen=True)
class NodeCoverageBucket:
    node_id: str
    start_at: str
    measured_count: int
    received_count: int
    success_ratio: float


def coverage_history_by_node(
    observations: list[Observation], interval_seconds: int
) -> list[NodeCoverageBucket]:
    """Aggregate measured observations by node and UTC epoch-aligned bucket."""
    if isinstance(interval_seconds, bool) or not isinstance(interval_seconds, int) or interval_seconds <= 0:
        raise ValueError("interval_seconds must be a positive integer")
    totals: dict[tuple[str, int], list[int]] = {}
    for item in observations:
        if item.kind != "measured":
            continue
        epoch = _parse_timestamp(item.observed_at).timestamp()
        start = floor(epoch / interval_seconds) * interval_seconds
        counts = totals.setdefault((item.node_id, start), [0, 0])
        counts[0] += 1
        counts[1] += int(item.received)

    result = []
    for (node_id, start), (measured, received) in sorted(totals.items()):
        timestamp = datetime.fromtimestamp(start, tz=timezone.utc).isoformat().replace("+00:00", "Z")
        result.append(NodeCoverageBucket(
            node_id=node_id,
            start_at=timestamp,
            measured_count=measured,
            received_count=received,
            success_ratio=received / measured,
        ))
    return result
