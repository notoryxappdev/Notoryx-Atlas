from notoryx_atlas.models import Link, Node
from notoryx_atlas.topology import connected_components, critical_nodes


def test_components_identify_partitioned_meshes():
    nodes = [Node(value, "meshcore", None, None, None, 1, "t") for value in ["a", "b", "c"]]
    links = [Link("a", "b", "t")]
    assert {frozenset(component) for component in connected_components(nodes, links)} == {
        frozenset({"a", "b"}),
        frozenset({"c"}),
    }


def test_critical_nodes_finds_bridge_between_mesh_segments():
    nodes = [Node(value, "meshcore", None, None, None, 1, "t") for value in ["a", "b", "c", "d"]]
    links = [Link("a", "b", "t"), Link("b", "c", "t"), Link("c", "d", "t")]
    assert critical_nodes(nodes, links) == {"b", "c"}


def test_cycle_has_no_critical_nodes():
    nodes = [Node(value, "meshcore", None, None, None, 1, "t") for value in ["a", "b", "c", "d"]]
    links = [
        Link("a", "b", "t"),
        Link("b", "c", "t"),
        Link("c", "d", "t"),
        Link("d", "a", "t"),
    ]
    assert critical_nodes(nodes, links) == set()


def test_unknown_link_endpoints_are_ignored():
    nodes = [Node("a", "meshcore", None, None, None, 1, "t")]
    assert connected_components(nodes, [Link("a", "missing", "t")]) == [{"a"}]
    assert critical_nodes(nodes, [Link("a", "missing", "t")]) == set()


def test_critical_nodes_handles_a_path_longer_than_the_recursion_limit():
    names = [f"n{index:05}" for index in range(5000)]
    nodes = [Node(name, "meshcore", None, None, None, 1.0, "t") for name in names]
    links = [Link(left, right, "t") for left, right in zip(names, names[1:])]
    assert critical_nodes(nodes, links) == set(names[1:-1])
