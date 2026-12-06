from notoryx_atlas.models import Link, Node
from notoryx_atlas.topology import connected_components

def test_components_identify_partitioned_meshes():
    nodes = [Node(value, "meshcore", None, None, None, 1, "t") for value in ["a", "b", "c"]]
    links = [Link("a", "b", "t")]
    assert {frozenset(component) for component in connected_components(nodes, links)} == {frozenset({"a", "b"}), frozenset({"c"})}
