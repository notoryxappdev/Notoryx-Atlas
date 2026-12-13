"""Per-node measured observation status summaries."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from .models import Node, Observation

@dataclass(frozen=True)
class NodeStatus:
    node_id: str
    measured_count: int
    received_count: int
    success_ratio: float | None
    latest_measured_at: str | None
    latest_received_at: str | None

def _parse(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z","+00:00"))
    except (AttributeError, ValueError) as exc:
        raise ValueError(f"invalid observation timestamp: {value!r}") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)

def node_statuses(nodes, observations) -> tuple[NodeStatus, ...]:
    """Summarize measured reception history for every known node.

    Inferred and predicted observations are excluded. Nodes with no measured
    samples are still returned with a None success ratio and timestamps.
    """
    node_ids = sorted({node.node_id for node in nodes})
    grouped = {node_id: [] for node_id in node_ids}
    for item in observations:
        if item.kind == "measured" and item.node_id in grouped:
            grouped[item.node_id].append(item)
    results = []
    for node_id in node_ids:
        records = grouped[node_id]
        ordered = sorted(records, key=lambda item: _parse(item.observed_at))
        received = [item for item in ordered if item.received]
        latest = ordered[-1].observed_at if ordered else None
        latest_received = max(received, key=lambda item: _parse(item.observed_at)).observed_at if received else None
        results.append(NodeStatus(
            node_id=node_id,
            measured_count=len(records),
            received_count=len(received),
            success_ratio=(len(received) / len(records)) if records else None,
            latest_measured_at=latest,
            latest_received_at=latest_received,
        ))
    return tuple(results)
