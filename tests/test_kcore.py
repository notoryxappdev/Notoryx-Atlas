import pytest
from notoryx_atlas.kcore import k_core_nodes, node_core_numbers
from notoryx_atlas.models import Link, Node

def n(x): return Node(x,"meshcore",None,None,None,1.0,"2026-01-01T00:00:00Z")
def e(a,b): return Link(a,b,"2026-01-01T00:00:00Z")
def test_triangle_and_attached_leaf():
    ns=[n(x) for x in "abcd"]; es=[e("a","b"),e("b","c"),e("c","a"),e("a","d")]
    assert node_core_numbers(ns,es)=={"a":2,"b":2,"c":2,"d":1}
    assert k_core_nodes(ns,es,2)=={"a","b","c"}
def test_path_and_isolate_have_core_number_one_and_zero():
    ns=[n(x) for x in "abcd"]; es=[e("a","b"),e("b","c")]
    assert node_core_numbers(ns,es)=={"a":1,"b":1,"c":1,"d":0}
def test_duplicate_self_unknown_edges_ignored():
    ns=[n(x) for x in "ab"]; es=[e("a","b"),e("a","b"),e("a","a"),e("a","x")]
    assert node_core_numbers(ns,es)=={"a":1,"b":1}
def test_invalid_k():
    with pytest.raises(ValueError,match="non-negative"): k_core_nodes([n("a")],[], -1)
