from xml.etree import ElementTree as ET
import pytest
from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.kml_export import dataset_to_kml

NS = {"k": "http://www.opengis.net/kml/2.2"}

def test_kml_exports_located_nodes_and_links():
    dataset = import_meshtastic({
        "observed_at": "2026-01-01T00:00:00Z",
        "nodes": [
            {"id": "a", "lat": 41.0, "lon": -73.0},
            {"id": "b", "lat": 42.0, "lon": -72.0},
            {"id": "c"},
        ],
        "links": [
            {"source": "a", "target": "b", "quality": 0.8},
            {"source": "a", "target": "c"},
        ],
        "observations": [{"node_id": "a", "received": True, "source": "collector"}],
    })
    root = ET.fromstring(dataset_to_kml(dataset))
    assert len(root.findall(".//k:Point", NS)) == 2
    assert len(root.findall(".//k:LineString", NS)) == 1
    assert root.find(".//k:LineString/k:coordinates", NS).text == "-73.0,41.0,0 -72.0,42.0,0"
    assert root.find(".//k:Data[@name='quality']/k:value", NS).text == "0.8"

def test_kml_requires_unique_nodes_and_known_link_endpoints():
    duplicate = import_meshtastic({
        "observed_at": "2026-01-01T00:00:00Z",
        "nodes": [{"id": "a"}, {"id": "a"}], "links": [], "observations": []
    })
    with pytest.raises(ValueError):
        dataset_to_kml(duplicate)
