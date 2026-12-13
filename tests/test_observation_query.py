import pytest

from notoryx_atlas.models import Observation
from notoryx_atlas.observation_query import filter_observations


def obs(node, at, source="field", kind="measured"):
    return Observation(node, True, at, source, 1.0, kind)


def test_filters_combine_and_preserve_input_order():
    items = [
        obs("a", "2026-12-06T00:00:00Z"),
        obs("b", "2026-12-06T00:01:00Z", source="gateway"),
        obs("a", "2026-12-06T00:02:00Z", kind="predicted"),
    ]
    result = filter_observations(
        items, node_ids={"a"}, sources={"field"}, kinds={"measured"},
        start_at="2026-12-06T00:00:00Z", end_at="2026-12-06T00:02:00Z",
    )
    assert result == [items[0]]


def test_time_range_is_inclusive_and_timezone_normalized():
    items = [obs("a", "2026-12-06T01:00:00+01:00"), obs("a", "2026-12-06T00:01:00Z")]
    assert filter_observations(items, start_at="2026-12-06T00:00:00Z",
                               end_at="2026-12-06T00:00:00Z") == [items[0]]


def test_empty_filter_matches_nothing_and_invalid_range_rejected():
    items = [obs("a", "2026-12-06T00:00:00Z")]
    assert filter_observations(items, sources=[]) == []
    with pytest.raises(ValueError):
        filter_observations(items, start_at="2026-12-07T00:00:00Z",
                            end_at="2026-12-06T00:00:00Z")
    with pytest.raises(ValueError):
        filter_observations(items, start_at="not-a-date")
