import os
import sqlite3
import stat
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from notoryx_atlas.adapters import ImportedDataset, import_meshcore, import_meshtastic
from notoryx_atlas.diff import diff_datasets
from notoryx_atlas.fingerprint import dataset_fingerprint
from notoryx_atlas.models import Link, Node, Observation
from notoryx_atlas.storage import SnapshotNotFoundError, SnapshotStore, StorageError

FIXTURE = Path(__file__).parent / "fixtures" / "synthetic_mesh_v1.json"
T0 = "2026-01-01T00:00:00Z"


@pytest.fixture
def store(tmp_path):
    return SnapshotStore(tmp_path / "atlas.db")


@pytest.fixture
def sample():
    return import_meshtastic(FIXTURE.read_bytes())


def node(**changes):
    values = dict(node_id="a", protocol="meshcore", latitude=None, longitude=None,
                  location_accuracy_m=None, confidence=1.0, observed_at=T0)
    return Node(**{**values, **changes})


def test_round_trip_survives_reopening(store, sample):
    saved = store.save(sample, source_name="field survey", imported_at=T0)
    reopened = SnapshotStore(store.path)
    assert reopened.load(saved.snapshot_id) == sample
    assert reopened.get(saved.snapshot_id) == saved
    assert saved.manifest.fingerprint == dataset_fingerprint(sample)


def test_order_duplicates_nulls_and_integer_values_are_preserved(store):
    link = Link("b", "a", T0)
    dataset = ImportedDataset(
        "meshcore",
        (node(node_id="b", confidence=1), node(latitude=0, longitude=-1.5), node()),
        (link, link, Link("a", "b", T0, 0.1)),
        (Observation("a", False, T0, "x", 0.25, "predicted"),
         Observation("missing", True, T0, "é", 1, "measured")),
    )
    loaded = store.load(store.save(dataset, source_name="s", imported_at=T0).snapshot_id)
    assert loaded == dataset
    assert dataset_fingerprint(loaded) == dataset_fingerprint(dataset)
    assert loaded.observations[0].received is False


def test_empty_dataset(store):
    dataset = ImportedDataset("meshcore", (), (), ())
    assert store.load(store.save(dataset, source_name="s", imported_at=T0).snapshot_id) == dataset


def test_list_is_newest_first_with_paging_and_protocol(store, sample):
    other = import_meshcore({"nodes": []})
    # A fractional second sorts wrongly as text, so this covers the numeric column.
    late = store.save(sample, source_name="late", imported_at="2026-01-01T00:00:00.5Z")
    early = store.save(other, source_name="early", imported_at=T0)
    offset = store.save(sample, source_name="offset", imported_at="2026-01-01T02:00:00+01:00")
    assert store.list() == (offset, late, early)
    assert store.list(limit=1, offset=1) == (late,)
    assert store.list(protocol="meshcore") == (early,)


@pytest.mark.parametrize("arguments", [{"limit": 0}, {"limit": True}, {"offset": -1}, {"limit": 1.5}])
def test_list_rejects_bad_paging(store, arguments):
    with pytest.raises(ValueError):
        store.list(**arguments)


def test_find_by_fingerprint(store, sample):
    first = store.save(sample, source_name="a", imported_at=T0)
    second = store.save(sample, source_name="b", imported_at="2026-01-02T00:00:00Z")
    assert store.find_by_fingerprint(first.manifest.fingerprint.upper()) == (second, first)
    assert store.find_by_fingerprint("0" * 64) == ()


def test_stored_snapshots_can_be_compared(store):
    before = store.save(ImportedDataset("meshcore", (node(),), (), ()), source_name="s", imported_at=T0)
    after = store.save(
        ImportedDataset("meshcore", (node(), node(node_id="b")), (), ()), source_name="s", imported_at=T0
    )
    diff = diff_datasets(store.load(before.snapshot_id), store.load(after.snapshot_id))
    assert diff.added_node_ids == ("b",)


def test_delete_removes_records_and_never_reuses_the_id(store, sample):
    saved = store.save(sample, source_name="s", imported_at=T0)
    store.delete(saved.snapshot_id)
    with sqlite3.connect(store.path) as connection:
        for table in ("snapshots", "nodes", "links", "observations"):
            assert connection.execute(f"SELECT count(*) FROM {table}").fetchone() == (0,)
    connection.close()
    for action in (store.get, store.load, store.delete):
        with pytest.raises(SnapshotNotFoundError):
            action(saved.snapshot_id)
    assert store.save(sample, source_name="s", imported_at=T0).snapshot_id > saved.snapshot_id


def test_deleted_content_is_not_left_in_the_file(store):
    dataset = ImportedDataset("meshcore", (node(node_id="very-recognizable-id"),), (), ())
    saved = store.save(dataset, source_name="s", imported_at=T0)
    assert b"very-recognizable-id" in store.path.read_bytes()
    store.delete(saved.snapshot_id)
    assert b"very-recognizable-id" not in store.path.read_bytes()


def test_delete_before_keeps_the_cutoff(store, sample):
    store.save(sample, source_name="old", imported_at="2025-12-31T23:59:59.999999Z")
    kept = store.save(sample, source_name="edge", imported_at=T0)
    assert store.delete_before(T0) == 1
    assert store.list() == (kept,)
    with pytest.raises(ValueError):
        store.delete_before("yesterday")


def test_failed_save_leaves_nothing_behind(store):
    # NaN passes the model's range check, but SQLite stores it as NULL.
    dataset = ImportedDataset("meshcore", (node(location_accuracy_m=float("nan")),), (), ())
    with pytest.raises(StorageError, match="exactly"):
        store.save(dataset, source_name="s", imported_at=T0)
    assert store.list() == ()


def test_load_detects_changed_records(store, sample):
    saved = store.save(sample, source_name="s", imported_at=T0)
    for statement in ("UPDATE nodes SET confidence = 0.123", "UPDATE nodes SET confidence = 9"):
        connection = sqlite3.connect(store.path)
        connection.execute(statement)
        connection.commit()
        connection.close()
        with pytest.raises(StorageError):
            store.load(saved.snapshot_id)


def test_rejects_files_that_are_not_atlas_databases(tmp_path):
    text = tmp_path / "notes.txt"
    text.write_text("not a database " * 100)
    foreign = tmp_path / "foreign.db"
    connection = sqlite3.connect(foreign)
    connection.execute("CREATE TABLE mine (x)")
    connection.commit()
    connection.close()
    for path in (text, foreign):
        before = path.read_bytes()
        with pytest.raises(StorageError):
            SnapshotStore(path)
        assert path.read_bytes() == before


def test_rejects_a_newer_schema(store):
    connection = sqlite3.connect(store.path)
    connection.execute("PRAGMA user_version = 99")
    connection.close()
    with pytest.raises(StorageError, match="schema 99"):
        SnapshotStore(store.path)


@pytest.mark.parametrize("path", ["", ":memory:"])
def test_requires_a_file_path(path):
    with pytest.raises(ValueError):
        SnapshotStore(path)


def test_removed_file_is_not_silently_recreated(store):
    store.path.unlink()
    with pytest.raises(StorageError):
        store.list()
    assert not store.path.exists()


@pytest.mark.skipif(os.name != "posix", reason="POSIX file modes")
def test_new_file_is_private_to_its_owner(store):
    assert stat.S_IMODE(store.path.stat().st_mode) == 0o600


def test_one_store_can_be_used_from_several_threads(store, sample):
    with ThreadPoolExecutor(4) as pool:
        saved = list(pool.map(
            lambda index: store.save(sample, source_name=f"s{index}", imported_at=T0), range(12)
        ))
    assert len({item.snapshot_id for item in saved}) == len(store.list()) == 12
