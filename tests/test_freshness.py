from datetime import datetime, timezone

import pytest

from notoryx_atlas.freshness import age_seconds, fresh_observations
from notoryx_atlas.models import Observation


def _observation(timestamp):
    return Observation("node-a", True, timestamp, "test", 1.0, "measured")


def test_stale_observations_are_excluded():
    now = datetime(2026, 1, 1, 0, 10, tzinfo=timezone.utc)
    items = [_observation("2026-01-01T00:09:00+00:00"), _observation("2026-01-01T00:00:00+00:00")]
    assert len(fresh_observations(items, now, 120)) == 1


def test_naive_timestamps_are_treated_as_utc():
    now = datetime(2026, 1, 1, 0, 10)
    assert age_seconds(_observation("2026-01-01T00:09:00"), now) == 60


def test_future_observation_age_is_clamped_to_zero():
    now = datetime(2026, 1, 1, 0, 10, tzinfo=timezone.utc)
    assert age_seconds(_observation("2026-01-01T00:11:00Z"), now) == 0


def test_invalid_timestamp_and_negative_threshold_are_rejected():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="invalid observation timestamp"):
        age_seconds(_observation("not-a-time"), now)
    with pytest.raises(ValueError, match="cannot be negative"):
        fresh_observations([], now, -1)
