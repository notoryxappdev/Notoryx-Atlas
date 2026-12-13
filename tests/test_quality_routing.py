import pytest
from notoryx_atlas.models import Link, Node
from notoryx_atlas.quality_routing import best_quality_path

def nodes(*ids):
    return [Node(i, "test", None, None, None, 1.0, "2026-01-01T00:00:00Z") for i in ids]

def test_prefers_higher_quality_route_over_fewer_hops():
    ns = nodes("a", "b", "c", "d")
    links = [Link("a", "d", "t", 0.1), Link("a", "b", "t", 0.9), Link("b", "c", "t", 0.9), Link("c", "d", "t", 0.9)]
    result = best_quality_path(ns, links, "a", "d")
    assert result.node_ids == ("a", "b", "c", "d")
    assert result.total_cost == pytest.approx(0.3)

def test_missing_quality_cost_and_disconnected_path():
    ns = nodes("a", "b", "c")
    links = [Link("a", "b", "t", None)]
    assert best_quality_path(ns, links, "a", "b").total_cost == 1.0
    assert best_quality_path(ns, links, "a", "c") is None
    assert best_quality_path(ns, links, "a", "b", missing_quality_cost=0.2).total_cost == 0.2

def test_invalid_missing_quality_cost_rejected():
    with pytest.raises(ValueError):
        best_quality_path(nodes("a", "b"), [], "a", "b", missing_quality_cost=2)
