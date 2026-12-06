import json

from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.serialization import dataset_to_dict, dataset_to_json


def sample():
    return import_meshtastic({
        "observed_at": "2026-12-05T12:00:00Z",
        "nodes": [{"id": "n1", "lat": 41.2, "lon": -73.1}],
        "links": [{"from": "n1", "to": "n2", "quality": 0.7}],
        "observations": [{"node_id": "n1", "received": True, "source": "survey"}],
    })


def test_export_uses_versioned_normalized_envelope():
    result = dataset_to_dict(sample())
    assert result["schema_version"] == "1.0"
    assert result["protocol"] == "meshtastic"
    assert result["nodes"][0]["id"] == "n1"
    assert result["links"][0]["target"] == "n2"
    assert result["observations"][0]["kind"] == "measured"


def test_json_export_round_trips_through_import_adapter():
    original = sample()
    encoded = dataset_to_json(original)
    decoded = import_meshtastic(encoded)
    assert decoded == original
    assert json.loads(encoded)["schema_version"] == "1.0"


def test_json_export_is_deterministic():
    assert dataset_to_json(sample()) == dataset_to_json(sample())
