import pytest
from notoryx_atlas.models import Link, Node
from notoryx_atlas.path_metrics import network_path_metrics

def nodes(*ids):
    return [Node(i, "test", None, None, None, 1.0, "2026-01-01T00:00:00Z") for i in ids]

def test_path_graph_average_diameter_and_global_efficiency():
    result = network_path_metrics(
        nodes("a", "b", "c", "d"),
        [Link("a", "b", "t"), Link("b", "c", "t"), Link("c", "d", "t")],
    )
    assert result.component_count == 1
    assert result.reachable_pair_count == 6
    assert result.unreachable_pair_count == 0
    assert result.average_shortest_path_length == pytest.approx(10 / 6)
    assert result.diameter == 3
    assert result.global_efficiency == pytest.approx((1 + 0.5 + 1/3 + 1 + 0.5 + 1) / 6)

def test_disconnected_graph_counts_unreachable_pairs():
    result = network_path_metrics(
        nodes("a", "b", "c"), [Link("a", "b", "t")]
    )
    assert result.component_count == 2
    assert result.reachable_pair_count == 1
    assert result.unreachable_pair_count == 2
    assert result.average_shortest_path_length == 1.0
    assert result.diameter == 1
    assert result.global_efficiency == pytest.approx(1 / 3)

def test_empty_and_single_node_graphs_have_no_path_average():
    assert network_path_metrics([], []).average_shortest_path_length is None
    result = network_path_metrics(nodes("a"), [])
    assert result.diameter is None
    assert result.global_efficiency == 0.0
