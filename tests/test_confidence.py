from notoryx_atlas.confidence import confidence_weighted_coverage
from notoryx_atlas.models import Observation

def observation(received, confidence, kind="measured"):
    return Observation(node_id="n1", received=received, observed_at="2026-12-06T00:00:00Z", source="test", confidence=confidence, kind=kind)

def test_confidence_weighted_coverage_weights_measured_results():
    assert confidence_weighted_coverage([observation(True, 0.9), observation(False, 0.1)]) == 0.9

def test_confidence_weighted_coverage_ignores_inferred_and_predicted():
    items = [observation(True, 0.5), observation(False, 0.5), observation(True, 1.0, "predicted"), observation(True, 1.0, "inferred")]
    assert confidence_weighted_coverage(items) == 0.5

def test_confidence_weighted_coverage_returns_zero_without_weight():
    assert confidence_weighted_coverage([]) == 0.0
    assert confidence_weighted_coverage([observation(True, 0.0)]) == 0.0

def test_confidence_weighted_coverage_accepts_generators():
    items = (item for item in [observation(True, 0.25), observation(False, 0.75)])
    assert confidence_weighted_coverage(items) == 0.25
