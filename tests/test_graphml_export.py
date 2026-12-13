from xml.etree import ElementTree as ET
import pytest
from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.graphml_export import dataset_to_graphml

def test_graphml_export_contains_nodes_edges_and_metadata():
    dataset = import_meshtastic({
        "observed_at": "2026-01-01T00:00:00Z",
        "nodes": [{"id": "b", "lat": 41.0, "lon": -73.0}, {"id": "a"}],
        "links": [{"source": "a", "target": "b", "quality": 0.8}],
        "observations": [{"node_id": "a", "received": True, "source": "x"}],
    })
    xml = dataset_to_graphml(dataset)
    root = ET.fromstring(xml)
    ns = {"g": "http://graphml.graphdrawing.org/xmlns"}
    assert len(root.findall("g:graph/g:node", ns)) == 2
    assert len(root.findall("g:graph/g:edge", ns)) == 1
    assert root.find("g:graph/g:edge/g:data[@key='e_quality']", ns).text == "0.8"

def test_graphml_requires_unique_nodes_and_known_endpoints():
    duplicate = import_meshtastic({
        "observed_at": "2026-01-01T00:00:00Z",
        "nodes": [{"id": "a"}, {"id": "a"}], "links": [], "observations": []
    })
    with pytest.raises(ValueError):
        dataset_to_graphml(duplicate)
