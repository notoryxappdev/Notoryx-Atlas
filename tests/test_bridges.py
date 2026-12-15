from notoryx_atlas.bridges import bridge_links
from notoryx_atlas.models import Link, Node

def node(value):
    return Node(value, "meshcore", None, None, None, 1.0, "t")

def link(a, b):
    return Link(a, b, "t")

def test_bridge_edges_between_groups():
    nodes = [node(x) for x in "abcde"]
    links = [link("a","b"), link("b","c"), link("c","a"), link("c","d"), link("d","e")]
    assert bridge_links(nodes, links) == [("c","d"), ("d","e")]

def test_parallel_edges_are_not_bridges():
    nodes = [node("a"), node("b")]
    assert bridge_links(nodes, [link("a","b"), link("b","a")]) == []

def test_ignores_unknown_endpoints_and_self_links():
    nodes = [node("a"), node("b"), node("c")]
    assert bridge_links(nodes, [link("a","b"), link("b","x"), link("c","c")]) == [("a","b")]

def test_handles_a_path_longer_than_the_recursion_limit():
    names = [f"n{index:05}" for index in range(5000)]
    assert len(bridge_links([node(name) for name in names], [link(a, b) for a, b in zip(names, names[1:])])) == 4999
