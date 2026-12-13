import pytest

from notoryx_atlas.models import Link, Node
from notoryx_atlas.placement import RelayCandidate, rank_relay_candidates


def node(node_id, lat, lon):
    return Node(node_id, "test", lat, lon, None, 1.0, "2026-01-01T00:00:00Z")


def test_ranks_candidate_touching_multiple_components_first():
    nodes = [node("a", 0.0, 0.0), node("b", 0.0, 0.02), node("c", 1.0, 1.0)]
    candidates = [
        RelayCandidate("isolated", 1.0, 1.0),
        RelayCandidate("bridge", 0.0, 0.01),
    ]
    scores = rank_relay_candidates(nodes, [], candidates, 1200)
    assert scores[0].candidate.candidate_id == "bridge"
    assert scores[0].component_count == 2
    assert scores[0].nearby_node_ids == ("a", "b")


def test_deduplicates_component_touch_and_validates_candidate_ids():
    nodes = [node("a", 0.0, 0.0), node("b", 0.0, 0.01)]
    linked = [Link("a", "b", "2026-01-01T00:00:00Z")]
    result = rank_relay_candidates(
        nodes, linked, [RelayCandidate("site", 0.0, 0.005)], 1000
    )
    assert result[0].component_count == 1
    with pytest.raises(ValueError):
        rank_relay_candidates(nodes, linked, [
            RelayCandidate("dup", 0.0, 0.0), RelayCandidate("dup", 0.0, 0.1)
        ], 1000)


def test_invalid_distance_rejected():
    with pytest.raises(ValueError):
        rank_relay_candidates([], [], [], -1)
