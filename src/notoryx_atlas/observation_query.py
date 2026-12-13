"""Composable filters for measured and modeled ATLAS observations."""
from __future__ import annotations

from datetime import datetime, timezone
from collections.abc import Iterable

from .models import Observation


def _utc(value: str | datetime, field: str) -> datetime:
    try:
        parsed = value if isinstance(value, datetime) else datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError, AttributeError) as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def filter_observations(
    observations: Iterable[Observation],
    *,
    node_ids: Iterable[str] | None = None,
    sources: Iterable[str] | None = None,
    kinds: Iterable[str] | None = None,
    start_at: str | datetime | None = None,
    end_at: str | datetime | None = None,
) -> list[Observation]:
    """Filter observations by identity, provenance, kind, and inclusive UTC range.

    Omitted filters impose no restriction. An empty supplied collection matches
    nothing. Input order is preserved and records are never modified.
    """
    nodes = None if node_ids is None else set(node_ids)
    source_set = None if sources is None else set(sources)
    kind_set = None if kinds is None else set(kinds)
    start = None if start_at is None else _utc(start_at, "start_at")
    end = None if end_at is None else _utc(end_at, "end_at")
    if start is not None and end is not None and start > end:
        raise ValueError("start_at must be earlier than or equal to end_at")

    result = []
    for item in observations:
        if nodes is not None and item.node_id not in nodes:
            continue
        if source_set is not None and item.source not in source_set:
            continue
        if kind_set is not None and item.kind not in kind_set:
            continue
        if start is not None or end is not None:
            timestamp = _utc(item.observed_at, "observation timestamp")
            if start is not None and timestamp < start:
                continue
            if end is not None and timestamp > end:
                continue
        result.append(item)
    return result
