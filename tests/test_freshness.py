from datetime import datetime, timezone
from notoryx_atlas.freshness import fresh_observations
from notoryx_atlas.models import Observation

def test_stale_observations_are_excluded():
    now = datetime(2026, 1, 1, 0, 10, tzinfo=timezone.utc)
    items = [Observation("a", True, "2026-01-01T00:09:00+00:00", "range", 1, "measured"), Observation("b", True, "2026-01-01T00:00:00+00:00", "range", 1, "measured")]
    assert [item.node_id for item in fresh_observations(items, now, 120)] == ["a"]
