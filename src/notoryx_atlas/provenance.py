"""Portable provenance manifests for normalized ATLAS datasets."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from .adapters import ImportedDataset
from .fingerprint import dataset_fingerprint


def _timestamp(value: str | datetime) -> str:
    try:
        parsed = value if isinstance(value, datetime) else datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError, AttributeError) as exc:
        raise ValueError("imported_at must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class DatasetManifest:
    source_name: str
    imported_at: str
    protocol: str
    node_count: int
    link_count: int
    observation_count: int
    fingerprint: str


def create_dataset_manifest(
    dataset: ImportedDataset, *, source_name: str, imported_at: str | datetime
) -> DatasetManifest:
    """Create a deterministic-content manifest with caller-supplied provenance."""
    if not isinstance(source_name, str) or not source_name.strip():
        raise ValueError("source_name must be a non-empty string")
    return DatasetManifest(
        source_name=source_name.strip(),
        imported_at=_timestamp(imported_at),
        protocol=dataset.protocol,
        node_count=len(dataset.nodes),
        link_count=len(dataset.links),
        observation_count=len(dataset.observations),
        fingerprint=dataset_fingerprint(dataset),
    )


def verify_dataset_manifest(dataset: ImportedDataset, manifest: DatasetManifest) -> bool:
    """Verify dataset identity and record counts against a manifest."""
    return (
        dataset.protocol == manifest.protocol
        and len(dataset.nodes) == manifest.node_count
        and len(dataset.links) == manifest.link_count
        and len(dataset.observations) == manifest.observation_count
        and dataset_fingerprint(dataset) == manifest.fingerprint
    )
