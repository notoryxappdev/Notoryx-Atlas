import pytest
from notoryx_atlas.models import Node, Observation
from notoryx_atlas.node_status import node_statuses

def node(name):
    return Node(name,"meshcore",None,None,None,1,"t1")

def obs(name, received, at, kind="measured"):
    return Observation(name,received,at,"field",1,kind)

def test_node_status_includes_only_measured_observations():
    result = node_statuses([node("b"),node("a")],[
        obs("a",True,"2026-12-01T00:00:00Z"),
        obs("a",False,"2026-12-02T00:00:00Z"),
        obs("a",True,"2026-12-03T00:00:00Z","predicted"),
        obs("b",False,"2026-12-01T00:00:00Z"),
    ])
    assert [item.node_id for item in result] == ["a","b"]
    assert result[0].measured_count == 2
    assert result[0].received_count == 1
    assert result[0].success_ratio == pytest.approx(0.5)
    assert result[0].latest_measured_at == "2026-12-02T00:00:00Z"
    assert result[0].latest_received_at == "2026-12-01T00:00:00Z"

def test_nodes_without_measurements_are_retained():
    result = node_statuses([node("a")],[])
    assert result[0].success_ratio is None
    assert result[0].latest_measured_at is None

def test_invalid_timestamp_is_reported():
    with pytest.raises(ValueError, match="invalid observation timestamp"):
        node_statuses([node("a")],[obs("a",True,"not-a-date")])
