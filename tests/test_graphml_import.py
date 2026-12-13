import pytest
from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.graphml_export import dataset_to_graphml
from notoryx_atlas.graphml_import import dataset_from_graphml


def test_graphml_export_import_round_trip_preserves_topology_metadata():
    original = import_meshtastic({
        "observed_at": "2026-01-01T00:00:00Z",
        "nodes": [
            {"id": "a", "lat": 41.0, "lon": -73.0, "confidence": 0.8},
            {"id": "b", "lat": 42.0, "lon": -72.0},
        ],
        "links": [{"source": "a", "target": "b", "quality": 0.7}],
        "observations": [{"node_id": "a", "received": True, "source": "collector"}],
    })
    imported = dataset_from_graphml(dataset_to_graphml(original))
    assert imported.protocol == "meshtastic"
    assert imported.nodes == original.nodes
    assert imported.links == original.links
    assert imported.observations == ()


def test_rejects_invalid_xml_directed_graph_and_unknown_endpoint():
    with pytest.raises(ValueError, match="invalid GraphML"):
        dataset_from_graphml("<not-xml")
    directed = '<graphml xmlns="http://graphml.graphdrawing.org/xmlns"><graph edgedefault="directed"/></graphml>'
    with pytest.raises(ValueError, match="undirected"):
        dataset_from_graphml(directed)
    unknown = '''<graphml xmlns="http://graphml.graphdrawing.org/xmlns">
      <graph edgedefault="undirected"><node id="a"/><edge source="a" target="b"/></graph>
    </graphml>'''
    with pytest.raises(ValueError, match="unknown node"):
        dataset_from_graphml(unknown)


def test_duplicate_node_ids_rejected():
    duplicate = '''<graphml xmlns="http://graphml.graphdrawing.org/xmlns">
      <graph edgedefault="undirected"><node id="a"/><node id="a"/></graph>
    </graphml>'''
    with pytest.raises(ValueError, match="duplicate"):
        dataset_from_graphml(duplicate)
