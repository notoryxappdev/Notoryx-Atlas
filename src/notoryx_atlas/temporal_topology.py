"""Time-aware topology snapshots from recorded timestamps."""
from datetime import datetime, timedelta, timezone
from .models import Link, Node

def _utc(value: str | datetime, field: str) -> datetime:
    try: parsed = value if isinstance(value, datetime) else datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError, AttributeError) as exc: raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None: parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)

def topology_snapshot(nodes: list[Node], links: list[Link], *, at: str | datetime, max_age: timedelta) -> tuple[list[Node], list[Link]]:
    """Keep records in inclusive [at-max_age, at]; future records are excluded.

    Links are kept only if both endpoints remain active. This timestamp filter
    does not prove live radio availability or infer unobserved connectivity.
    """
    if not isinstance(max_age, timedelta) or max_age < timedelta(0): raise ValueError("max_age must be a non-negative timedelta")
    instant = _utc(at, "at"); cutoff = instant - max_age
    active = [n for n in nodes if cutoff <= _utc(n.observed_at, "node observed_at") <= instant]
    ids = {n.node_id for n in active}
    edges = [e for e in links if e.source in ids and e.target in ids and cutoff <= _utc(e.observed_at, "link observed_at") <= instant]
    return active, edges
