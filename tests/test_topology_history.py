import pytest
from notoryx_atlas.models import Link, Node
from notoryx_atlas.topology_history import topology_history

def nodes(*ids):
    return [Node(i, "test", None, None, None, 1.0, "2026-01-01T00:00:00Z") for i in ids]

def test_snapshots_are_independent_time_buckets():
    ns = nodes("a", "b", "c")
    links = [Link("a", "b", "2026-01-01T00:00:01Z"), Link("b", "c", "2026-01-01T00:01:01Z")]
    result = topology_history(ns, links, 60)
    assert len(result) == 2
    assert result[0].component_count == 2
    assert result[0].isolated_node_ids == ("c",)
    assert result[1].component_count == 2
    assert result[1].isolated_node_ids == ("a",)

def test_interval_must_be_positive_integer():
    with pytest.raises(ValueError):
        topology_history([], [], -1)
