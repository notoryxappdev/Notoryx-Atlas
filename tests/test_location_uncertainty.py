import pytest
from notoryx_atlas.location_uncertainty import classify_nodes_by_radius
from notoryx_atlas.models import Node

def node(node_id, lat, lon, accuracy):
    return Node(node_id, "test", lat, lon, accuracy, 1.0, "2026-01-01T00:00:00Z")

def test_radius_classification_uses_accuracy_bounds():
    nodes = [
        node("inside", 0, 0, 10),
        node("outside", 0, 0.02, 10),
        node("uncertain", 0, 0.009, 200),
        node("unknown_accuracy", 0, 0.001, None),
        node("unlocated", None, None, None),
    ]
    result = classify_nodes_by_radius(nodes, 0, 0, 1000)
    assert result.definitely_inside_node_ids == ("inside",)
    assert result.definitely_outside_node_ids == ("outside",)
    assert result.indeterminate_node_ids == ("uncertain", "unknown_accuracy")
    assert result.unlocated_node_ids == ("unlocated",)

def test_radius_validation():
    with pytest.raises(ValueError):
        classify_nodes_by_radius([], 0, 0, -1)
    with pytest.raises(ValueError):
        classify_nodes_by_radius([], 91, 0, 1)
