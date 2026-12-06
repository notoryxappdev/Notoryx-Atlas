from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.validation import validate_dataset


def test_integrity_report_detects_duplicates_dangling_links_and_unknown_observations():
    dataset = import_meshtastic({
        "observed_at": "2026-12-05T12:00:00Z",
        "nodes": [{"id": "n1"}, {"id": "n1"}],
        "links": [{"source": "n1", "target": "missing"}, {"source": "n1", "target": "n1"}],
        "observations": [{"node_id": "ghost", "received": False, "source": "survey"}],
    })
    codes = [issue.code for issue in validate_dataset(dataset)]
    assert codes == [
        "duplicate_node_id",
        "unknown_link_endpoint",
        "self_link",
        "unknown_observation_node",
    ]


def test_clean_dataset_has_no_integrity_issues():
    dataset = import_meshtastic({
        "observed_at": "2026-12-05T12:00:00Z",
        "nodes": [{"id": "n1"}, {"id": "n2"}],
        "links": [{"source": "n1", "target": "n2"}],
        "observations": [{"node_id": "n1", "received": True, "source": "survey"}],
    })
    assert validate_dataset(dataset) == []


def test_issue_order_is_deterministic():
    dataset = import_meshtastic({
        "observed_at": "2026-12-05T12:00:00Z",
        "nodes": [{"id": "z"}, {"id": "a"}, {"id": "z"}],
        "links": [{"source": "x", "target": "y"}],
        "observations": [{"node_id": "q", "received": True, "source": "survey"}],
    })
    assert validate_dataset(dataset) == validate_dataset(dataset)
