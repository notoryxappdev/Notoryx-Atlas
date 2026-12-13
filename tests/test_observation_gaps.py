import pytest
from notoryx_atlas.models import Observation
from notoryx_atlas.observation_gaps import observation_gaps

def obs(node, at, kind="measured"):
    return Observation(node, True, at, "collector", 1.0, kind)

def test_detects_gaps_between_measured_observations_only():
    items = [
        obs("a", "2026-01-01T00:00:00Z"),
        obs("a", "2026-01-01T00:10:00Z", "predicted"),
        obs("a", "2026-01-01T01:00:00Z"),
        obs("b", "2026-01-01T00:00:00Z"),
    ]
    result = observation_gaps(items, minimum_gap_seconds=1800)
    assert len(result) == 1
    assert result[0].node_id == "a"
    assert result[0].gap_seconds == 3600

def test_threshold_must_be_positive():
    with pytest.raises(ValueError):
        observation_gaps([], minimum_gap_seconds=0)
