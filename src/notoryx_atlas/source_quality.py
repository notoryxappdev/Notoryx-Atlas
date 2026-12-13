"""Measured observation summaries grouped by reporting source."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timezone

from .history import _parse_timestamp
from .models import Observation


@dataclass(frozen=True)
class SourceQualitySummary:
    source: str
    measured_count: int
    received_count: int
    success_ratio: float
    latest_measured_at: str


def source_quality_summaries(observations: list[Observation]) -> list[SourceQualitySummary]:
    """Summarize measured receive outcomes by source, excluding modeled records."""
    totals: dict[str, list[object]] = {}
    for item in observations:
        if item.kind != "measured":
            continue
        timestamp = _parse_timestamp(item.observed_at)
        values = totals.setdefault(item.source, [0, 0, timestamp])
        values[0] = int(values[0]) + 1
        values[1] = int(values[1]) + int(item.received)
        if timestamp > values[2]:
            values[2] = timestamp

    result = []
    for source, (measured, received, latest) in sorted(totals.items()):
        latest_at = latest.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        result.append(SourceQualitySummary(
            source=source,
            measured_count=int(measured),
            received_count=int(received),
            success_ratio=int(received) / int(measured),
            latest_measured_at=latest_at,
        ))
    return result
