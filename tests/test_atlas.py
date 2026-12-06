from notoryx_atlas.analysis import coverage_ratio, isolated_nodes
from notoryx_atlas.models import Link, Node, Observation

def test_isolated_nodes_uses_observed_links():
    nodes = [Node("a","meshtastic",None,None,None,1,"t"), Node("b","meshtastic",None,None,None,1,"t")]
    assert isolated_nodes(nodes, [Link("a","a","t")]) == {"b"}

def test_coverage_ignores_predictions():
    items = [Observation("a", True, "t", "range", 1, "measured"), Observation("a", False, "t", "model", .5, "predicted")]
    assert coverage_ratio(items) == 1.0
