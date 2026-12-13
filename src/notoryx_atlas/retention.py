"""Explicit, non-destructive observation retention helpers."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone

from .models import Observation


def _utc(value: str | datetime) -> datetime:
    try:
        parsed = value if isinstance(value, datetime) else datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError, AttributeError) as exc:
        raise ValueError("cutoff must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


@dataclass(frozen=True)
class RetentionResult:
    retained: tuple[Observation, ...]
    expired: tuple[Observation, ...]


def partition_observations(
    observations: Iterable[Observation],
    *,
    before: str | datetime,
    kinds: Iterable[str] | None = None,
) -> RetentionResult:
    """Partition observations older than a cutoff without mutating input.

    The cutoff is exclusive: records exactly at the cutoff are retained.
    When kinds is omitted, every observation kind is eligible; when supplied,
    only those kinds can expire. An empty kinds collection expires none.
    Input order is preserved in both result tuples.
    """
    cutoff = _utc(before)
    eligible = None if kinds is None else set(kinds)
    retained: list[Observation] = []
    expired: list[Observation] = []
    for item in observations:
        timestamp = _utc(item.observed_at)
        if timestamp < cutoff and (eligible is None or item.kind in eligible):
            expired.append(item)
        else:
            retained.append(item)
    return RetentionResult(tuple(retained), tuple(expired))
