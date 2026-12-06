import pytest
from notoryx_atlas.models import Node
from notoryx_atlas.privacy import redact_node_locations

def node(node_id="n1", latitude=41.234567, longitude=-72.987654):
    return Node(node_id, "meshcore", latitude, longitude, 15.0, 0.8, "2026-12-06T00:00:00Z")

def test_redaction_rounds_coordinates_and_preserves_other_fields():
    original = node()
    result = redact_node_locations([original], precision=2)[0]
    assert (result.latitude, result.longitude) == (41.23, -72.99)
    assert result.node_id == original.node_id
    assert result.location_accuracy_m == original.location_accuracy_m
    assert original.latitude == 41.234567
    assert result is not original

def test_redaction_preserves_nodes_without_coordinates():
    unlocated = node(latitude=None, longitude=None)
    assert redact_node_locations([unlocated])[0] is unlocated

@pytest.mark.parametrize("precision", [-1, 7, 1.5, True, "2"])
def test_redaction_rejects_invalid_precision(precision):
    with pytest.raises(ValueError):
        redact_node_locations([node()], precision=precision)

def test_redaction_accepts_empty_iterable():
    assert redact_node_locations([]) == []
