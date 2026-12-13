from datetime import timedelta
import pytest
from notoryx_atlas.models import Link, Node
from notoryx_atlas.temporal_topology import topology_snapshot

def n(x,t): return Node(x,"meshtastic",None,None,None,1.0,t)
def e(a,b,t): return Link(a,b,t)
def test_inclusive_window_and_endpoint_filter():
    ns=[n("a","2026-01-01T11:00:00Z"),n("b","2026-01-01T12:00:00Z"),n("old","2026-01-01T10:59:59Z"),n("future","2026-01-01T12:00:01Z")]
    es=[e("a","b","2026-01-01T11:00:00Z"),e("a","old","2026-01-01T11:30:00Z")]
    active,edges=topology_snapshot(ns,es,at="2026-01-01T12:00:00Z",max_age=timedelta(hours=1))
    assert [x.node_id for x in active]==["a","b"] and edges==[es[0]]
def test_naive_timestamp_is_utc():
    active,_=topology_snapshot([n("a","2026-01-01T12:00:00Z")],[],at="2026-01-01T12:00:00",max_age=timedelta(0))
    assert [x.node_id for x in active]==["a"]
def test_negative_age_rejected():
    with pytest.raises(ValueError,match="non-negative"): topology_snapshot([],[],at="2026-01-01T12:00:00Z",max_age=timedelta(seconds=-1))
def test_invalid_timestamp_rejected():
    with pytest.raises(ValueError,match="ISO-8601"): topology_snapshot([n("a","bad")],[],at="2026-01-01T12:00:00Z",max_age=timedelta(hours=1))
