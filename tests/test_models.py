import pytest

from notoryx_atlas.models import Link, Node, Observation


def test_node_requires_coordinate_pair():
    with pytest.raises(ValueError, match="provided together"):
        Node("n1", "meshcore", 41.0, None, None, 1.0, "2026-01-01T00:00:00Z")


@pytest.mark.parametrize("latitude,longitude", [(91, 0), (0, 181)])
def test_node_rejects_out_of_range_coordinates(latitude, longitude):
    with pytest.raises(ValueError):
        Node("n1", "meshcore", latitude, longitude, None, 1.0, "t")


@pytest.mark.parametrize("confidence", [-0.1, 1.1])
def test_node_rejects_invalid_confidence(confidence):
    with pytest.raises(ValueError, match="confidence"):
        Node("n1", "meshcore", None, None, None, confidence, "t")


def test_link_rejects_invalid_quality():
    with pytest.raises(ValueError, match="quality"):
        Link("a", "b", "t", 1.5)


def test_observation_rejects_unknown_kind():
    with pytest.raises(ValueError, match="kind"):
        Observation("a", True, "t", "field-survey", 1.0, "guess")
