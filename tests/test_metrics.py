from notoryx_atlas.metrics import degree_by_node, network_summary
from notoryx_atlas.models import Link, Node


def node(node_id):
    return Node(node_id, "meshcore", None, None, None, 1.0, "2026-12-06T00:00:00Z")


def test_degree_counts_unique_valid_neighbors_and_keeps_isolated_nodes():
    nodes = [node("a"), node("b"), node("c")]
    links = [
        Link("a", "b", "2026-12-06T00:00:00Z"),
        Link("b", "a", "2026-12-06T00:01:00Z"),
        Link("a", "missing", "2026-12-06T00:02:00Z"),
    ]
    assert degree_by_node(nodes, links) == {"a": 1, "b": 1, "c": 0}


def test_network_summary_reports_density_components_and_resilience():
    nodes = [node("a"), node("b"), node("c"), node("d")]
    links = [
        Link("a", "b", "2026-12-06T00:00:00Z"),
        Link("b", "c", "2026-12-06T00:00:00Z"),
    ]
    result = network_summary(nodes, links)
    assert result.node_count == 4
    assert result.link_count == 2
    assert result.component_count == 2
    assert result.isolated_node_ids == ("d",)
    assert result.critical_node_ids == ("b",)
    assert result.density == 2 / 6


def test_empty_and_single_node_summaries_have_zero_density():
    assert network_summary([], []).density == 0.0
    assert network_summary([node("a")], []).density == 0.0
