import pytest

from notoryx_atlas.analysis import coverage_by_node, coverage_gaps
from notoryx_atlas.models import Observation


def obs(node, received, kind="measured"):
    return Observation(node, received, "2026-01-01T00:00:00Z", "test", 1.0, kind)


def test_coverage_is_summarized_per_node_using_measured_data_only():
    items = [obs("a", True), obs("a", False), obs("b", True), obs("b", True, "predicted")]
    assert coverage_by_node(items) == {"a": 0.5}
    assert coverage_gaps(items, 0.75) == {"a"}


def test_coverage_gap_threshold_is_inclusive():
    assert coverage_gaps([obs("a", True), obs("a", False)], 0.5) == set()


def test_invalid_coverage_threshold_is_rejected():
    with pytest.raises(ValueError, match="between 0 and 1"):
        coverage_gaps([], 1.1)
