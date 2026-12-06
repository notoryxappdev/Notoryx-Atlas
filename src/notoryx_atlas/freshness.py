"""Time-aware filtering for observations.

Timestamps without an explicit offset are interpreted as UTC. Future-dated
observations have an age of zero so clock skew does not make them stale.
"""
from datetime import datetime, timezone

from .models import Observation


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def age_seconds(observation: Observation, now: datetime) -> float:
    """Return non-negative observation age in seconds, normalizing to UTC."""
    try:
        observed = datetime.fromisoformat(observation.observed_at.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid observation timestamp: {observation.observed_at!r}") from exc
    return max(0.0, (_as_utc(now) - _as_utc(observed)).total_seconds())


def fresh_observations(
    observations: list[Observation], now: datetime, max_age_seconds: float
) -> list[Observation]:
    """Return observations no older than max_age_seconds.

    A zero threshold retains only observations at the current instant (or
    future-dated observations, which are treated as age zero).
    """
    if max_age_seconds < 0:
        raise ValueError("max_age_seconds cannot be negative")
    return [
        item for item in observations
        if age_seconds(item, now) <= max_age_seconds
    ]
