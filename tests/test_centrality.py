import pytest
from notoryx_atlas.centrality import node_betweenness_centrality
from notoryx_atlas.models import Link, Node

def nodes(*ids):
    return [Node(i, "test", None, None, None, 1.0, "2026-01-01T00:00:00Z") for i in ids]

def test_path_middle_nodes_have_highest_normalized_betweenness():
    ns = nodes("a", "b", "c", "d")
    links = [Link("a", "b", "t"), Link("b", "c", "t"), Link("c", "d", "t")]
    result = node_betweenness_centrality(ns, links)
    assert result == {"a": 0.0, "b": pytest.approx(2 / 3), "c": pytest.approx(2 / 3), "d": 0.0}

def test_triangle_has_zero_betweenness_and_unnormalized_path_score():
    triangle = node_betweenness_centrality(
        nodes("a", "b", "c"),
        [Link("a", "b", "t"), Link("b", "c", "t"), Link("a", "c", "t")],
    )
    assert all(value == 0 for value in triangle.values())
    raw = node_betweenness_centrality(
        nodes("a", "b", "c"), [Link("a", "b", "t"), Link("b", "c", "t")],
        normalized=False,
    )
    assert raw["b"] == 1.0

def test_disconnected_nodes_and_invalid_normalized_flag():
    assert node_betweenness_centrality(nodes("a", "b", "c"), []) == {"a": 0.0, "b": 0.0, "c": 0.0}
    with pytest.raises(ValueError):
        node_betweenness_centrality(nodes("a"), [], normalized=1)
