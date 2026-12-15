"""SQLite persistence for normalized ATLAS dataset snapshots.

Each saved dataset becomes one immutable snapshot. Records keep their input
order and duplicates, so a loaded snapshot has the fingerprint it was saved
with. Only the Python standard library is used.
"""
from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .adapters import ImportedDataset
from .fingerprint import dataset_fingerprint
from .models import Link, Node, Observation
from .provenance import DatasetManifest, create_dataset_manifest, verify_dataset_manifest
from .retention import _utc

SCHEMA_VERSION = 1
_APPLICATION_ID = 0x41544C53  # "ATLS"
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

# Numeric record columns have no declared type on purpose: SQLite would turn
# integers into floats in a REAL column, which changes the fingerprint.
_SCHEMA = (
    """CREATE TABLE snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_name TEXT NOT NULL,
        imported_at TEXT NOT NULL,
        imported_at_us INTEGER NOT NULL,
        protocol TEXT NOT NULL,
        node_count INTEGER NOT NULL,
        link_count INTEGER NOT NULL,
        observation_count INTEGER NOT NULL,
        fingerprint TEXT NOT NULL
    )""",
    "CREATE INDEX snapshots_by_time ON snapshots (imported_at_us, id)",
    """CREATE TABLE nodes (
        snapshot_id INTEGER NOT NULL REFERENCES snapshots (id) ON DELETE CASCADE,
        position INTEGER NOT NULL,
        node_id TEXT NOT NULL,
        protocol TEXT NOT NULL,
        latitude,
        longitude,
        location_accuracy_m,
        confidence NOT NULL,
        observed_at TEXT NOT NULL,
        PRIMARY KEY (snapshot_id, position)
    ) WITHOUT ROWID""",
    """CREATE TABLE links (
        snapshot_id INTEGER NOT NULL REFERENCES snapshots (id) ON DELETE CASCADE,
        position INTEGER NOT NULL,
        source TEXT NOT NULL,
        target TEXT NOT NULL,
        observed_at TEXT NOT NULL,
        quality,
        PRIMARY KEY (snapshot_id, position)
    ) WITHOUT ROWID""",
    """CREATE TABLE observations (
        snapshot_id INTEGER NOT NULL REFERENCES snapshots (id) ON DELETE CASCADE,
        position INTEGER NOT NULL,
        node_id TEXT NOT NULL,
        received INTEGER NOT NULL,
        observed_at TEXT NOT NULL,
        source TEXT NOT NULL,
        confidence NOT NULL,
        kind TEXT NOT NULL,
        PRIMARY KEY (snapshot_id, position)
    ) WITHOUT ROWID""",
)

_SNAPSHOT_COLUMNS = (
    "id, source_name, imported_at, protocol, node_count, link_count, observation_count, fingerprint"
)


class StorageError(RuntimeError):
    """The database cannot be used, or a snapshot does not match its record."""


class SnapshotNotFoundError(LookupError):
    """No snapshot has the requested identifier."""


@dataclass(frozen=True)
class StoredSnapshot:
    snapshot_id: int
    manifest: DatasetManifest


def _microseconds(value: str | datetime) -> int:
    return (_utc(value) - _EPOCH) // timedelta(microseconds=1)


def _snapshot(row: tuple) -> StoredSnapshot:
    return StoredSnapshot(row[0], DatasetManifest(*row[1:]))


def _read_dataset(connection: sqlite3.Connection, snapshot_id: int, protocol: str) -> ImportedDataset:
    def rows(columns: str, table: str) -> sqlite3.Cursor:
        return connection.execute(
            f"SELECT {columns} FROM {table} WHERE snapshot_id = ? ORDER BY position", (snapshot_id,)
        )

    return ImportedDataset(
        protocol=protocol,
        nodes=tuple(
            Node(*row)
            for row in rows(
                "node_id, protocol, latitude, longitude, location_accuracy_m, confidence, observed_at",
                "nodes",
            )
        ),
        links=tuple(Link(*row) for row in rows("source, target, observed_at, quality", "links")),
        observations=tuple(
            Observation(row[0], bool(row[1]), *row[2:])
            for row in rows("node_id, received, observed_at, source, confidence, kind", "observations")
        ),
    )


class SnapshotStore:
    """Store and retrieve dataset snapshots in one SQLite file.

    Every call opens its own connection, so one store can be shared between
    threads. A new file is created readable and writable by its owner only,
    because snapshots can contain node locations.
    """

    def __init__(self, path: str | os.PathLike[str]) -> None:
        if os.fspath(path) in ("", ":memory:"):
            raise ValueError("path must name a database file")
        self._path = Path(path).absolute()
        os.close(os.open(self._path, os.O_RDWR | os.O_CREAT, 0o600))
        self._prepare()

    @property
    def path(self) -> Path:
        return self._path

    @contextmanager
    def _transaction(self, *, write: bool = False) -> Iterator[sqlite3.Connection]:
        try:
            # mode=rw: a file removed after opening is an error, not a new empty store.
            connection = sqlite3.connect(
                f"{self._path.as_uri()}?mode=rw", uri=True, timeout=10, isolation_level=None
            )
            try:
                connection.execute("PRAGMA foreign_keys = ON")
                # Overwrite deleted rows, so removed locations do not stay in the file.
                connection.execute("PRAGMA secure_delete = ON")
                connection.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                try:
                    yield connection
                    connection.execute("COMMIT")
                except BaseException:
                    if connection.in_transaction:
                        connection.execute("ROLLBACK")
                    raise
            finally:
                connection.close()
        except sqlite3.Error as exc:
            raise StorageError(f"ATLAS database error: {exc}") from exc

    def _prepare(self) -> None:
        with self._transaction(write=True) as connection:
            application_id = connection.execute("PRAGMA application_id").fetchone()[0]
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            tables = connection.execute("SELECT count(*) FROM sqlite_master").fetchone()[0]
            if application_id == 0 and version == 0 and tables == 0:
                for statement in _SCHEMA:
                    connection.execute(statement)
                connection.execute(f"PRAGMA application_id = {_APPLICATION_ID}")
                connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
            elif application_id != _APPLICATION_ID:
                raise StorageError("file is not an ATLAS database")
            elif version != SCHEMA_VERSION:
                raise StorageError(
                    f"ATLAS database schema {version} is not supported (expected {SCHEMA_VERSION})"
                )

    def save(
        self, dataset: ImportedDataset, *, source_name: str, imported_at: str | datetime
    ) -> StoredSnapshot:
        """Save a dataset as a new snapshot, or save nothing if any part fails.

        Saving the same content twice creates two snapshots. Use
        ``find_by_fingerprint`` first when repeated imports should be skipped.
        """
        manifest = create_dataset_manifest(dataset, source_name=source_name, imported_at=imported_at)
        with self._transaction(write=True) as connection:
            snapshot_id = connection.execute(
                """INSERT INTO snapshots (source_name, imported_at, imported_at_us, protocol,
                       node_count, link_count, observation_count, fingerprint)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    manifest.source_name,
                    manifest.imported_at,
                    _microseconds(manifest.imported_at),
                    manifest.protocol,
                    manifest.node_count,
                    manifest.link_count,
                    manifest.observation_count,
                    manifest.fingerprint,
                ),
            ).lastrowid
            connection.executemany(
                "INSERT INTO nodes VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    (snapshot_id, index, item.node_id, item.protocol, item.latitude, item.longitude,
                     item.location_accuracy_m, item.confidence, item.observed_at)
                    for index, item in enumerate(dataset.nodes)
                ),
            )
            connection.executemany(
                "INSERT INTO links VALUES (?, ?, ?, ?, ?, ?)",
                (
                    (snapshot_id, index, item.source, item.target, item.observed_at, item.quality)
                    for index, item in enumerate(dataset.links)
                ),
            )
            connection.executemany(
                "INSERT INTO observations VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    (snapshot_id, index, item.node_id, item.received, item.observed_at, item.source,
                     item.confidence, item.kind)
                    for index, item in enumerate(dataset.observations)
                ),
            )
            stored = _read_dataset(connection, snapshot_id, manifest.protocol)
            if dataset_fingerprint(stored) != manifest.fingerprint:
                raise StorageError("dataset contains values that SQLite cannot store exactly")
        return StoredSnapshot(snapshot_id, manifest)

    def get(self, snapshot_id: int) -> StoredSnapshot:
        """Return one snapshot's manifest without loading its records."""
        with self._transaction() as connection:
            return self._get(connection, snapshot_id)

    def _get(self, connection: sqlite3.Connection, snapshot_id: int) -> StoredSnapshot:
        row = connection.execute(
            f"SELECT {_SNAPSHOT_COLUMNS} FROM snapshots WHERE id = ?", (snapshot_id,)
        ).fetchone()
        if row is None:
            raise SnapshotNotFoundError(f"no snapshot with id {snapshot_id}")
        return _snapshot(row)

    def load(self, snapshot_id: int) -> ImportedDataset:
        """Load a snapshot's dataset and verify it against its manifest."""
        with self._transaction() as connection:
            stored = self._get(connection, snapshot_id)
            try:
                dataset = _read_dataset(connection, snapshot_id, stored.manifest.protocol)
                intact = verify_dataset_manifest(dataset, stored.manifest)
            except (TypeError, ValueError) as exc:
                raise StorageError(f"snapshot {snapshot_id} contains invalid records") from exc
        if not intact:
            raise StorageError(f"snapshot {snapshot_id} does not match its saved fingerprint")
        return dataset

    def list(
        self, *, protocol: str | None = None, limit: int = 100, offset: int = 0
    ) -> tuple[StoredSnapshot, ...]:
        """Return snapshot manifests, newest import first."""
        for name, value, minimum in (("limit", limit, 1), ("offset", offset, 0)):
            if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
                raise ValueError(f"{name} must be an integer of at least {minimum}")
        with self._transaction() as connection:
            rows = connection.execute(
                f"""SELECT {_SNAPSHOT_COLUMNS} FROM snapshots
                    WHERE ? IS NULL OR protocol = ?
                    ORDER BY imported_at_us DESC, id DESC LIMIT ? OFFSET ?""",
                (protocol, protocol, limit, offset),
            ).fetchall()
        return tuple(_snapshot(row) for row in rows)

    def find_by_fingerprint(self, fingerprint: str) -> tuple[StoredSnapshot, ...]:
        """Return every snapshot with this exact content, newest import first."""
        with self._transaction() as connection:
            rows = connection.execute(
                f"""SELECT {_SNAPSHOT_COLUMNS} FROM snapshots WHERE fingerprint = ?
                    ORDER BY imported_at_us DESC, id DESC""",
                (fingerprint.lower(),),
            ).fetchall()
        return tuple(_snapshot(row) for row in rows)

    def delete(self, snapshot_id: int) -> None:
        """Permanently delete one snapshot and its records."""
        with self._transaction(write=True) as connection:
            if connection.execute("DELETE FROM snapshots WHERE id = ?", (snapshot_id,)).rowcount == 0:
                raise SnapshotNotFoundError(f"no snapshot with id {snapshot_id}")

    def delete_before(self, cutoff: str | datetime) -> int:
        """Permanently delete snapshots imported before a cutoff and return the count.

        The cutoff is exclusive: a snapshot imported exactly then is kept.
        """
        with self._transaction(write=True) as connection:
            return connection.execute(
                "DELETE FROM snapshots WHERE imported_at_us < ?", (_microseconds(cutoff),)
            ).rowcount
