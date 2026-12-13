import pytest
from notoryx_atlas.edge_centrality import edge_betweenness_centrality
from notoryx_atlas.models import Link, Node

def nodes(*ids):
    return [Node(i, "test", None, None, None, 1.0, "2026-01-01T00:00:00Z") for i in ids]

def test_path_graph_edge_scores():
    ns = nodes("a", "b", "c", "d")
    links = [Link("a", "b", "t"), Link("b", "c", "t"), Link("c", "d", "t")]
    result = edge_betweenness_centrality(ns, links)
    assert result[("a", "b")] == pytest.approx(0.5)
    assert result[("b", "c")] == pytest.approx(2 / 3)
    assert result[("c", "d")] == pytest.approx(0.5)

def test_triangle_scores_and_raw_path_score():
    ns = nodes("a", "b", "c")
    triangle = [Link("a", "b", "t"), Link("b", "c", "t"), Link("a", "c", "t")]
    assert all(value == pytest.approx(1 / 3) for value in edge_betweenness_centrality(ns, triangle).values())
    path = edge_betweenness_centrality(ns, triangle[:2], normalized=False)
    assert path[("a", "b")] == 2.0
    assert path[("b", "c")] == 2.0

def test_duplicate_edges_are_counted_once_and_invalid_flag_rejected():
    ns = nodes("a", "b")
    result = edge_betweenness_centrality(ns, [Link("a", "b", "t"), Link("b", "a", "t")])
    assert result == {("a", "b"): 1.0}
    with pytest.raises(ValueError):
        edge_betweenness_centrality(ns, [], normalized=1)
