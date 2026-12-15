import json

import pytest

from notoryx_atlas.adapters import import_meshcore, import_meshtastic


def test_meshtastic_import_accepts_node_map_and_nested_position():
    dataset = import_meshtastic({
        "observed_at": "2026-12-05T12:00:00Z",
        "nodes": {
            "123": {"user": {"longName": "Relay"}, "position": {"latitude": 41.2, "longitude": -73.1}}
        },
        "links": [{"from": "123", "to": "456", "quality": 0.8}],
        "observations": [{"nodeId": "123", "heard": True, "source": "field-log"}],
    })
    assert dataset.protocol == "meshtastic"
    assert dataset.nodes[0].node_id == "123"
    assert dataset.nodes[0].latitude == 41.2
    assert dataset.links[0].target == "456"
    assert dataset.observations[0].kind == "measured"


def test_meshcore_import_accepts_json_text_and_public_key():
    payload = json.dumps({
        "timestamp": "2026-12-05T12:00:00Z",
        "contacts": [{"publicKey": "abc123", "lat": 40.0, "lon": -72.0}],
    })
    dataset = import_meshcore(payload)
    assert dataset.protocol == "meshcore"
    assert dataset.nodes[0].node_id == "abc123"
    assert dataset.nodes[0].longitude == -72.0


def test_import_rejects_invalid_json_and_missing_timestamps():
    with pytest.raises(ValueError, match="invalid JSON"):
        import_meshtastic("{not-json}")
    with pytest.raises(ValueError, match="timestamp"):
        import_meshcore({"nodes": [{"id": "n1"}]})


def test_import_rejects_malformed_links_and_observations():
    with pytest.raises(ValueError, match="source/from"):
        import_meshtastic({"links": [{"source": "a"}], "observed_at": "t"})
    with pytest.raises(ValueError, match="boolean received"):
        import_meshcore({
            "observed_at": "t",
            "observations": [{"node_id": "a", "received": "yes", "source": "test"}],
        })


def test_import_rejects_invalid_coordinates():
    with pytest.raises(ValueError, match="latitude"):
        import_meshtastic({
            "observed_at": "t",
            "nodes": [{"id": "n1", "lat": 95, "lon": 10}],
        })


@pytest.mark.parametrize("value", ["1e999", "NaN", "-Infinity", "1" + "0" * 400])
def test_import_rejects_numbers_that_are_not_finite(value):
    with pytest.raises(ValueError, match="finite"):
        import_meshcore('{"observed_at": "t", "nodes": [{"id": "a", "accuracy": %s}]}' % value)
