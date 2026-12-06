import pytest

from notoryx_atlas.history import coverage_history
from notoryx_atlas.models import Observation


def observation(at, received, kind="measured"):
    return Observation("node-a", received, at, "field-survey", 1.0, kind)


def test_history_groups_measured_observations_into_utc_buckets():
    items = [
        observation("2026-12-06T00:00:05Z", True),
        observation("2026-12-06T00:00:55Z", False),
        observation("2026-12-06T00:01:02Z", True),
        observation("2026-12-06T00:00:10Z", True, "predicted"),
    ]
    result = coverage_history(items, 60)
    assert len(result) == 2
    assert result[0].start_at == "2026-12-06T00:00:00Z"
    assert (result[0].measured_count, result[0].received_count, result[0].success_ratio) == (2, 1, 0.5)
    assert result[1].start_at == "2026-12-06T00:01:00Z"
    assert result[1].success_ratio == 1.0


def test_history_normalizes_offsets_and_naive_timestamps_to_utc():
    items = [
        observation("2026-12-06T01:00:10+01:00", True),
        observation("2026-12-06T00:00:20", False),
    ]
    result = coverage_history(items, 60)
    assert len(result) == 1
    assert result[0].start_at == "2026-12-06T00:00:00Z"
    assert result[0].measured_count == 2


def test_history_rejects_invalid_interval_and_timestamp():
    with pytest.raises(ValueError):
        coverage_history([], 0)
    with pytest.raises(ValueError):
        coverage_history([observation("not-a-date", True)], 60)


def test_history_returns_empty_for_no_measured_records():
    assert coverage_history([observation("2026-12-06T00:00:00Z", True, "inferred")], 60) == []
