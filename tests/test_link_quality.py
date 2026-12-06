from notoryx_atlas.link_quality import link_quality_by_node
from notoryx_atlas.models import Link, Node
import pytest

def node(value):
    return Node(value, "meshcore", None, None, None, 1.0, "t")

def link(a, b, q):
    return Link(a, b, "t", q)

def test_quality_summary_per_endpoint():
    nodes = [node(x) for x in "abc"]
    result = link_quality_by_node(nodes, [link("a","b",0.4), link("b","c",0.8)])
    assert result["b"].link_count == 2
    assert result["b"].mean_quality == pytest.approx(0.6)
    assert result["b"].minimum_quality == 0.4
    assert result["b"].maximum_quality == 0.8

def test_omits_missing_or_invalid_links():
    nodes = [node("a"), node("b")]
    assert link_quality_by_node(nodes, [link("a","b",None), link("a","x",0.9), link("a","a",0.5)]) == {}
