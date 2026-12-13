from notoryx_atlas.clustering import average_clustering_coefficient, clustering_coefficients
from notoryx_atlas.models import Link, Node

def n(x): return Node(x, "meshcore", None, None, None, 1.0, "2026-01-01T00:00:00Z")
def e(a,b): return Link(a,b,"2026-01-01T00:00:00Z")
def test_triangle():
    ns=[n(x) for x in "abc"]; es=[e("a","b"),e("b","c"),e("c","a")]
    assert clustering_coefficients(ns,es)=={"a":1.0,"b":1.0,"c":1.0}
    assert average_clustering_coefficient(ns,es)==1.0

def test_wedge_and_isolate_are_zero():
    assert clustering_coefficients([n(x) for x in "abcd"],[e("a","b"),e("a","c")])=={"a":0.0,"b":0.0,"c":0.0,"d":0.0}

def test_duplicate_self_and_unknown_links_ignored():
    ns=[n(x) for x in "abc"]; es=[e("a","b"),e("a","b"),e("a","a"),e("a","c"),e("b","c"),e("a","x")]
    assert clustering_coefficients(ns,es)["a"]==1.0

def test_empty_average(): assert average_clustering_coefficient([],[])==0.0
