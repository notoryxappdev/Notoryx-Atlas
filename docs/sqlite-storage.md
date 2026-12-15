# SQLite storage

`SnapshotStore` saves normalized datasets in one SQLite file, using only the Python standard library.

```python
from notoryx_atlas.adapters import import_meshcore
from notoryx_atlas.storage import SnapshotStore

store = SnapshotStore("atlas.db")
dataset = import_meshcore(open("export.json", "rb").read())
saved = store.save(dataset, source_name="field survey", imported_at="2026-01-01T12:00:00Z")

store.list(protocol="meshcore", limit=20)   # manifests, newest import first
store.load(saved.snapshot_id)               # the full dataset
store.delete_before("2025-01-01T00:00:00Z") # returns how many were deleted
```

## Behavior

- Each save creates one immutable snapshot with a manifest: source name, import time, protocol, record counts and SHA-256 fingerprint. There is no update operation.
- Record order, duplicates and missing values are kept. `load` checks the dataset against its manifest and raises `StorageError` if the file was changed.
- A save either completes or leaves nothing behind. Values SQLite cannot store exactly, such as NaN, are refused.
- Saving the same content twice creates two snapshots. Call `find_by_fingerprint` first to skip repeats.
- Unknown snapshot IDs raise `SnapshotNotFoundError`. IDs are not reused after deletion.
- Files that are not ATLAS databases, or use an unsupported schema version, are refused and left unchanged.
- A store can be shared between threads. Writers wait up to 10 seconds for each other.

## Privacy

Snapshots can contain precise node locations, and **the file is not encrypted**. On macOS and Linux a new file is readable and writable by its owner only; an existing file keeps its permissions. Deleted rows are overwritten in the database file, but copies and backups are not affected. Use the redaction helpers in `location-privacy.md` before saving data you plan to share.
