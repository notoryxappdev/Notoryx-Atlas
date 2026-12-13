import pytest
from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.geojson import dataset_to_geojson
from notoryx_atlas.geojson_import import dataset_from_geojson

def sample():
    return import_meshtastic({
        "observed_at": "2026-12-06T00:00:00Z",
        "nodes": [{"id":"a","lat":41,"lon":-72},{"id":"b","lat":42,"lon":-73},{"id":"c"}],
        "links": [{"source":"a","target":"b","quality":0.7},{"source":"a","target":"c"}],
        "observations": [],
    })

def test_geojson_round_trip_preserves_located_nodes_and_mappable_links():
    original = sample()
    restored = dataset_from_geojson(dataset_to_geojson(original))
    assert restored.protocol == original.protocol
    assert restored.nodes == original.nodes[:2]
    assert restored.links == original.links[:1]
    assert restored.observations == ()

def test_rejects_non_feature_collection_and_duplicate_nodes():
    with pytest.raises(ValueError, match="FeatureCollection"):
        dataset_from_geojson({"type":"Feature"})
    feature = {"type":"Feature","id":"a","geometry":{"type":"Point","coordinates":[-72,41]},"properties":{"feature_type":"node","node_id":"a","protocol":"meshcore","observed_at":"t1"}}
    with pytest.raises(ValueError, match="duplicate node"):
        dataset_from_geojson({"type":"FeatureCollection","features":[feature,feature]})
