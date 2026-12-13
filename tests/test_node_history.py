import pytest

from notoryx_atlas.models import Observation
from notoryx_atlas.node_history import coverage_history_by_node


def obs(node, at, received=True, kind="measured"):
    return Observation(node, received, at, "survey", 1.0, kind)


def test_history_is_partitioned_by_node_and_bucket():
    items = [
        obs("b", "2026-12-06T00:00:01Z", True),
        obs("a", "2026-12-06T00:00:02Z", False),
        obs("a", "2026-12-06T00:00:30Z", True),
        obs("a", "2026-12-06T00:00:10Z", True, "predicted"),
    ]
    result = coverage_history_by_node(items, 60)
    assert [(x.node_id, x.measured_count, x.received_count) for x in result] == [
        ("a", 2, 1), ("b", 1, 1)
    ]
    assert result[0].success_ratio == 0.5


def test_node_history_rejects_invalid_interval_and_timestamp():
    with pytest.raises(ValueError):
        coverage_history_by_node([], True)
    with pytest.raises(ValueError):
        coverage_history_by_node([obs("a", "bad")], 60)


def test_empty_history_when_no_measured_records():
    assert coverage_history_by_node([obs("a", "bad", kind="inferred")], 60) == []
