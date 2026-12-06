import pytest

from notoryx_atlas.analysis import coverage_by_node, coverage_gaps
from notoryx_atlas.models import Observation


def obs(node, received, kind="measured"):
    return Observation(
        node_id=node,
        received=received,
        observed_at="2026-01-01T00:00:00Z",
        source="test",
        confidence=1.0,
        kind=kind,
    )


def test_coverage_is_summarized_per_node_using_measured_data_only():
    items = [
        obs("a", True),
        obs("a", False),
        obs("b", True),
        obs("b", True, "predicted"),
        obs("c", True, "inferred"),
    ]
    assert coverage_by_node(items) == {"a": 0.5, "b": 1.0}
    assert coverage_gaps(items, 0.75) == {"a"}


def test_predicted_only_nodes_are_omitted_from_measured_coverage():
    assert coverage_by_node([obs("forecast-only", True, "predicted")]) == {}


def test_inferred_only_nodes_are_omitted_from_measured_coverage():
    assert coverage_by_node([obs("inferred-only", True, "inferred")]) == {}


def test_coverage_gap_threshold_is_inclusive():
    assert coverage_gaps([obs("a", True), obs("a", False)], 0.5) == set()


def test_invalid_coverage_threshold_is_rejected():
    with pytest.raises(ValueError, match="between 0 and 1"):
        coverage_gaps([], 1.1)
