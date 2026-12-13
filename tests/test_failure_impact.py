import pytest
from notoryx_atlas.failure_impact import analyze_node_failure
from notoryx_atlas.models import Link, Node

def nodes(*ids):
    return [Node(i, "test", None, None, None, 1.0, "2026-01-01T00:00:00Z") for i in ids]

def test_articulation_node_failure_reports_fragmented_pairs():
    ns = nodes("a", "b", "c", "d")
    links = [Link("a", "b", "t"), Link("b", "c", "t"), Link("c", "d", "t")]
    result = analyze_node_failure(ns, links, "b")
    assert result.baseline_component_count == 1
    assert result.post_failure_component_count == 2
    assert result.separated_pair_count == 2
    assert result.resulting_components == (("a",), ("c", "d"))

def test_noncritical_and_unknown_node():
    ns = nodes("a", "b", "c")
    links = [Link("a", "b", "t"), Link("b", "c", "t"), Link("a", "c", "t")]
    result = analyze_node_failure(ns, links, "b")
    assert result.post_failure_component_count == 1
    assert result.separated_pair_count == 0
    with pytest.raises(ValueError):
        analyze_node_failure(ns, links, "missing")
