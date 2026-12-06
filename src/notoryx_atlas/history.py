"""Time-bucketed measured coverage history."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import floor

from .models import Observation


@dataclass(frozen=True)
class CoverageBucket:
    start_at: str
    measured_count: int
    received_count: int
    success_ratio: float


def _parse_timestamp(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid observation timestamp: {value!r}") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def coverage_history(
    observations: list[Observation], interval_seconds: int
) -> list[CoverageBucket]:
    """Aggregate measured observations into UTC epoch-aligned time buckets.

    Inferred and predicted records are excluded. Empty buckets are omitted;
    callers can render gaps between returned bucket timestamps explicitly.
    """
    if isinstance(interval_seconds, bool) or not isinstance(interval_seconds, int) or interval_seconds <= 0:
        raise ValueError("interval_seconds must be a positive integer")
    totals: dict[int, list[int]] = {}
    for observation in observations:
        if observation.kind != "measured":
            continue
        timestamp = _parse_timestamp(observation.observed_at)
        epoch = timestamp.timestamp()
        bucket_start = floor(epoch / interval_seconds) * interval_seconds
        counts = totals.setdefault(bucket_start, [0, 0])
        counts[0] += 1
        counts[1] += int(observation.received)

    result = []
    for bucket_start, (measured, received) in sorted(totals.items()):
        start_at = datetime.fromtimestamp(bucket_start, tz=timezone.utc).isoformat().replace("+00:00", "Z")
        result.append(CoverageBucket(
            start_at=start_at,
            measured_count=measured,
            received_count=received,
            success_ratio=received / measured,
        ))
    return result
