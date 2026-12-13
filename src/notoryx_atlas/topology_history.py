"""Time-bucketed structural snapshots from timestamped link records."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from math import floor
from .history import _parse_timestamp
from .models import Link, Node
from .topology import connected_components, critical_nodes

@dataclass(frozen=True)
class TopologySnapshot:
    start_at: str
    link_record_count: int
    component_count: int
    isolated_node_ids: tuple[str, ...]
    critical_node_ids: tuple[str, ...]

def topology_history(nodes: list[Node], links: list[Link], interval_seconds: int) -> list[TopologySnapshot]:
    """Summarize links observed within each UTC epoch-aligned time bucket.

    Each bucket is an independent snapshot containing only links timestamped
    in that bucket; snapshots are not cumulative and do not infer link expiry.
    """
    if isinstance(interval_seconds, bool) or not isinstance(interval_seconds, int) or interval_seconds <= 0:
        raise ValueError("interval_seconds must be a positive integer")
    buckets: dict[int, list[Link]] = {}
    for link in links:
        epoch = _parse_timestamp(link.observed_at).timestamp()
        start = floor(epoch / interval_seconds) * interval_seconds
        buckets.setdefault(start, []).append(link)
    result = []
    known = {node.node_id for node in nodes}
    for start, bucket_links in sorted(buckets.items()):
        components = connected_components(nodes, bucket_links)
        incident = {
            node_id for link in bucket_links
            if link.source in known and link.target in known and link.source != link.target
            for node_id in (link.source, link.target)
        }
        isolated = tuple(sorted(known - incident))
        timestamp = datetime.fromtimestamp(start, tz=timezone.utc).isoformat().replace("+00:00", "Z")
        result.append(TopologySnapshot(
            start_at=timestamp,
            link_record_count=len(bucket_links),
            component_count=len(components),
            isolated_node_ids=isolated,
            critical_node_ids=tuple(sorted(critical_nodes(nodes, bucket_links))),
        ))
    return result
