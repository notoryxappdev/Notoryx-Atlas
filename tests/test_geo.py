import pytest

from notoryx_atlas.geo import haversine_distance_m, nodes_within_radius
from notoryx_atlas.models import Node


def node(node_id, lat, lon):
    return Node(node_id, "meshcore", lat, lon, None, 1.0, "2026-12-05T00:00:00Z")


def test_same_coordinate_has_zero_distance():
    assert haversine_distance_m(41.0, -73.0, 41.0, -73.0) == 0


def test_distance_is_symmetric_and_reasonable_for_one_degree_latitude():
    forward = haversine_distance_m(0, 0, 1, 0)
    reverse = haversine_distance_m(1, 0, 0, 0)
    assert forward == pytest.approx(reverse)
    assert forward == pytest.approx(111_195, rel=0.002)


def test_radius_search_filters_and_sorts_nodes():
    nodes = [node("far", 42, -73), node("near", 41.001, -73), node("unknown", None, None)]
    matches = nodes_within_radius(nodes, 41, -73, 200)
    assert [item.node_id for item, _ in matches] == ["near"]


def test_invalid_coordinates_and_radius_are_rejected():
    with pytest.raises(ValueError, match="latitude"):
        haversine_distance_m(91, 0, 0, 0)
    with pytest.raises(ValueError, match="radius_m"):
        nodes_within_radius([], 0, 0, -1)
