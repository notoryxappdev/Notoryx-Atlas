import pytest

from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.provenance import create_dataset_manifest, verify_dataset_manifest


def dataset(latitude=41.0):
    return import_meshtastic({
        "observed_at": "2026-12-06T00:00:00Z",
        "nodes": [{"id": "a", "lat": latitude, "lon": -73.0}],
        "links": [],
        "observations": [],
    })


def test_manifest_records_source_counts_and_fingerprint():
    data = dataset()
    manifest = create_dataset_manifest(
        data, source_name="field-import.json", imported_at="2026-12-06T01:00:00-05:00"
    )
    assert manifest.imported_at == "2026-12-06T06:00:00Z"
    assert manifest.node_count == 1
    assert verify_dataset_manifest(data, manifest)


def test_manifest_detects_changed_dataset():
    manifest = create_dataset_manifest(
        dataset(), source_name="sample", imported_at="2026-12-06T00:00:00Z"
    )
    assert not verify_dataset_manifest(dataset(42.0), manifest)


def test_manifest_requires_source_name():
    with pytest.raises(ValueError):
        create_dataset_manifest(dataset(), source_name=" ", imported_at="2026-12-06T00:00:00Z")
