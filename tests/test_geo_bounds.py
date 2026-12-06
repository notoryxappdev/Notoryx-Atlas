import pytest
from notoryx_atlas.geo_bounds import nodes_in_bounds
from notoryx_atlas.models import Node

def node(node_id, lat, lon):
    return Node(node_id, "meshtastic", lat, lon, None, 1.0, "2026-12-06T00:00:00Z")

def test_nodes_in_bounds_is_inclusive_and_preserves_order():
    nodes = [node("inside", 41.0, -72.0), node("edge", 40.0, -73.0), node("outside", 39.9, -72.0), node("unlocated", None, None)]
    assert [item.node_id for item in nodes_in_bounds(nodes, 40, -73, 42, -71)] == ["inside", "edge"]

def test_nodes_in_bounds_supports_antimeridian_crossing():
    nodes = [node("east", 10, 179), node("west", 10, -179), node("middle", 10, 0)]
    assert [item.node_id for item in nodes_in_bounds(nodes, -5, 170, 15, -170)] == ["east", "west"]

@pytest.mark.parametrize("bounds", [(-91, -10, 10, 10), (0, -10, 91, 10), (11, -10, 10, 10), (0, -181, 10, 10), (0, -10, 10, 181)])
def test_nodes_in_bounds_reject_invalid_bounds(bounds):
    with pytest.raises(ValueError):
        nodes_in_bounds([], *bounds)

def test_nodes_in_bounds_accepts_empty_iterable():
    assert nodes_in_bounds([], -90, -180, 90, 180) == []
