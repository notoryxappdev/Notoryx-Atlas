import pytest

from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.fingerprint import dataset_fingerprint, verify_dataset_fingerprint


def sample():
    return import_meshtastic({
        "observed_at": "2026-12-06T00:00:00Z",
        "nodes": [{"id": "a", "lat": 41.0, "lon": -73.0}],
        "links": [],
        "observations": [],
    })


def test_fingerprint_is_deterministic_and_verifiable():
    dataset = sample()
    digest = dataset_fingerprint(dataset)
    assert len(digest) == 64
    assert verify_dataset_fingerprint(dataset, digest)
    assert verify_dataset_fingerprint(dataset, digest.upper())


def test_fingerprint_changes_when_content_changes():
    original = sample()
    changed = import_meshtastic({
        "observed_at": "2026-12-06T00:00:00Z",
        "nodes": [{"id": "a", "lat": 42.0, "lon": -73.0}],
        "links": [],
        "observations": [],
    })
    assert dataset_fingerprint(original) != dataset_fingerprint(changed)


def test_invalid_fingerprint_format_rejected():
    with pytest.raises(ValueError):
        verify_dataset_fingerprint(sample(), "not-a-digest")
