from notoryx_atlas.models import Link, Node
from notoryx_atlas.routing import shortest_path


def node(node_id):
    return Node(node_id, "meshcore", None, None, None, 1.0, "2026-12-06T00:00:00Z")


def test_shortest_path_returns_minimum_hop_route():
    nodes = [node(value) for value in ("a", "b", "c", "d", "e")]
    links = [
        Link("a", "b", "t"),
        Link("b", "d", "t"),
        Link("a", "c", "t"),
        Link("c", "e", "t"),
        Link("e", "d", "t"),
    ]
    assert shortest_path(nodes, links, "a", "d") == ["a", "b", "d"]


def test_path_is_deterministic_for_equal_length_routes():
    nodes = [node(value) for value in ("a", "b", "c", "d")]
    links = [Link("a", "c", "t"), Link("c", "d", "t"), Link("a", "b", "t"), Link("b", "d", "t")]
    assert shortest_path(nodes, links, "a", "d") == ["a", "b", "d"]


def test_missing_or_disconnected_nodes_return_none_and_same_node_returns_self():
    nodes = [node("a"), node("b"), node("c")]
    links = [Link("a", "b", "t")]
    assert shortest_path(nodes, links, "a", "c") is None
    assert shortest_path(nodes, links, "missing", "a") is None
    assert shortest_path(nodes, links, "a", "a") == ["a"]
