import json

from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.geojson import dataset_to_geojson, dataset_to_geojson_dict


def sample():
    return import_meshtastic({
        "observed_at": "2026-12-06T00:00:00Z",
        "nodes": [
            {"id": "a", "lat": 41.0, "lon": -72.0},
            {"id": "b", "lat": 42.0, "lon": -73.0},
            {"id": "c"},
        ],
        "links": [
            {"source": "a", "target": "b"},
            {"source": "a", "target": "c"},
        ],
        "observations": [],
    })


def test_geojson_exports_points_and_only_locatable_links():
    result = dataset_to_geojson_dict(sample())
    assert result["type"] == "FeatureCollection"
    assert [item["geometry"]["type"] for item in result["features"]] == ["Point", "Point", "LineString"]
    assert result["features"][0]["geometry"]["coordinates"] == [-72.0, 41.0]
    assert result["features"][2]["properties"]["source"] == "a"


def test_geojson_text_is_valid_and_deterministic():
    dataset = sample()
    encoded = dataset_to_geojson(dataset)
    assert json.loads(encoded) == dataset_to_geojson_dict(dataset)
    assert encoded == dataset_to_geojson(dataset)
