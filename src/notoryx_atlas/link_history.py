"""Time-bucketed history for supplied link-quality measurements."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import floor

from .history import _parse_timestamp
from .models import Link


@dataclass(frozen=True)
class LinkQualityBucket:
    source: str
    target: str
    start_at: str
    sample_count: int
    mean_quality: float
    minimum_quality: float
    maximum_quality: float


def link_quality_history(links: list[Link], interval_seconds: int) -> list[LinkQualityBucket]:
    """Aggregate non-null link quality by canonical pair and UTC time bucket.

    Endpoint order is normalized because ATLAS topology links are undirected.
    Links without a quality measurement are ignored. Empty buckets are omitted.
    """
    if isinstance(interval_seconds, bool) or not isinstance(interval_seconds, int) or interval_seconds <= 0:
        raise ValueError("interval_seconds must be a positive integer")
    totals: dict[tuple[str, str, int], list[float]] = {}
    for link in links:
        if link.quality is None:
            continue
        source, target = sorted((link.source, link.target))
        epoch = _parse_timestamp(link.observed_at).timestamp()
        start = floor(epoch / interval_seconds) * interval_seconds
        totals.setdefault((source, target, start), []).append(link.quality)

    result = []
    for (source, target, start), values in sorted(totals.items()):
        start_at = datetime.fromtimestamp(start, tz=timezone.utc).isoformat().replace("+00:00", "Z")
        result.append(LinkQualityBucket(
            source=source,
            target=target,
            start_at=start_at,
            sample_count=len(values),
            mean_quality=sum(values) / len(values),
            minimum_quality=min(values),
            maximum_quality=max(values),
        ))
    return result
