import pytest
from notoryx_atlas.models import Node, Observation
from notoryx_atlas.spatial_grid import aggregate_measured_coverage

def node(name, lat, lon):
    return Node(name, "meshcore", lat, lon, None, 1.0, "t1")

def obs(name, received, kind="measured"):
    return Observation(name, received, "t1", "field", 1.0, kind)

def test_aggregates_measured_observations_by_degree_cell():
    cells = aggregate_measured_coverage(
        [node("a", 41.01, -72.01), node("b", 41.02, -72.02), node("c", 42, -72)],
        [obs("a", True), obs("a", False), obs("b", True), obs("c", False, "predicted")],
        0.1,
    )
    assert len(cells) == 1
    assert cells[0].node_count == 2
    assert cells[0].observation_count == 3
    assert cells[0].received_count == 2
    assert cells[0].success_ratio == pytest.approx(2 / 3)
    assert cells[0].south == pytest.approx(41.0)
    assert cells[0].west == pytest.approx(-72.1)

def test_empty_input_and_invalid_cell_size():
    assert aggregate_measured_coverage([], []) == ()
    with pytest.raises(ValueError):
        aggregate_measured_coverage([], [], 0)
