import json
from pathlib import Path

from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.analysis import coverage_ratio, isolated_nodes
from notoryx_atlas.topology import connected_components, critical_nodes


FIXTURE = Path(__file__).parent / "fixtures" / "synthetic_mesh_v1.json"


def test_synthetic_sample_is_importable_and_analyzable():
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    dataset = import_meshtastic(payload)

    assert len(dataset.nodes) == 4
    assert len(dataset.links) == 3
    assert len(dataset.observations) == 4
    assert coverage_ratio(list(dataset.observations)) == 0.75
    assert isolated_nodes(list(dataset.nodes), list(dataset.links)) == set()
    assert connected_components(list(dataset.nodes), list(dataset.links)) == [
        {"mesh-a1", "mesh-a2", "mesh-a3", "mesh-a4"}
    ]
    assert critical_nodes(list(dataset.nodes), list(dataset.links)) == {"mesh-a2"}
