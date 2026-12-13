import pytest
from notoryx_atlas.link_failure import analyze_link_failure
from notoryx_atlas.models import Link, Node

def nodes(*ids):
    return [Node(i, "test", None, None, None, 1.0, "2026-01-01T00:00:00Z") for i in ids]

def test_bridge_link_failure_reports_disconnected_pairs():
    ns = nodes("a", "b", "c")
    links = [Link("a", "b", "t"), Link("b", "c", "t")]
    result = analyze_link_failure(ns, links, 0)
    assert result.post_failure_component_count == 2
    assert result.separated_pair_count == 2
    assert result.resulting_components == (("a",), ("b", "c"))

def test_parallel_link_record_prevents_false_outage():
    ns = nodes("a", "b")
    links = [Link("a", "b", "t"), Link("b", "a", "t")]
    result = analyze_link_failure(ns, links, 0)
    assert result.post_failure_component_count == 1
    assert result.separated_pair_count == 0

def test_invalid_link_index_rejected():
    with pytest.raises(ValueError):
        analyze_link_failure(nodes("a"), [], 0)
