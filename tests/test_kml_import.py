import pytest
from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.kml_export import dataset_to_kml
from notoryx_atlas.kml_import import dataset_from_kml


def test_kml_export_import_round_trip_preserves_topology():
    original = import_meshtastic({
        "observed_at": "2026-01-01T00:00:00Z",
        "nodes": [
            {"id": "a", "lat": 41.0, "lon": -73.0, "confidence": 0.8},
            {"id": "b", "lat": 42.0, "lon": -72.0},
        ],
        "links": [{"source": "a", "target": "b", "quality": 0.7}],
        "observations": [{"node_id": "a", "received": True, "source": "collector"}],
    })
    imported = dataset_from_kml(dataset_to_kml(original))
    assert imported.protocol == "meshtastic"
    assert imported.nodes == original.nodes
    assert imported.links == original.links
    assert imported.observations == ()


def test_rejects_invalid_kml_duplicate_nodes_and_unknown_links():
    with pytest.raises(ValueError, match="invalid KML"):
        dataset_from_kml("<broken")
    duplicate = '''<kml xmlns="http://www.opengis.net/kml/2.2"><Document>
      <Placemark><name>a</name><Point><coordinates>1,2</coordinates></Point></Placemark>
      <Placemark><name>a</name><Point><coordinates>3,4</coordinates></Point></Placemark>
    </Document></kml>'''
    with pytest.raises(ValueError, match="duplicate"):
        dataset_from_kml(duplicate)
    unknown = '''<kml xmlns="http://www.opengis.net/kml/2.2"><Document>
      <Placemark><name>a</name><Point><coordinates>1,2</coordinates></Point></Placemark>
      <Placemark><LineString><coordinates>1,2 3,4</coordinates></LineString>
        <ExtendedData><Data name="source"><value>a</value></Data><Data name="target"><value>b</value></Data></ExtendedData>
      </Placemark>
    </Document></kml>'''
    with pytest.raises(ValueError, match="unknown node"):
        dataset_from_kml(unknown)
