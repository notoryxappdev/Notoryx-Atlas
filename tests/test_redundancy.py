import pytest

from notoryx_atlas.models import Link, Node
from notoryx_atlas.redundancy import node_disjoint_path_count


def nodes(*ids):
    return [Node(node_id=i, protocol="test", latitude=None, longitude=None,
                 location_accuracy_m=None, confidence=1.0,
                 observed_at="2026-01-01T00:00:00Z") for i in ids]


def test_counts_independent_routes_and_bottleneck():
    ns = nodes("a", "b", "c", "d", "e")
    links = [Link("a", "b", "t"), Link("b", "d", "t"),
             Link("a", "c", "t"), Link("c", "d", "t"),
             Link("d", "e", "t")]
    assert node_disjoint_path_count(ns, links, "a", "d") == 2
    assert node_disjoint_path_count(ns, links, "a", "e") == 1


def test_disconnected_and_duplicate_links():
    ns = nodes("a", "b", "c")
    links = [Link("a", "b", "t"), Link("a", "b", "t")]
    assert node_disjoint_path_count(ns, links, "a", "b") == 1
    assert node_disjoint_path_count(ns, links, "a", "c") == 0


def test_invalid_terminals_rejected():
    with pytest.raises(ValueError):
        node_disjoint_path_count(nodes("a"), [], "a", "missing")
    with pytest.raises(ValueError):
        node_disjoint_path_count(nodes("a"), [], "a", "a")
