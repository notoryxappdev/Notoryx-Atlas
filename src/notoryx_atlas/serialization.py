"""Stable JSON serialization for normalized ATLAS datasets."""
from __future__ import annotations

import json
from typing import Any

from .adapters import ImportedDataset


def dataset_to_dict(dataset: ImportedDataset) -> dict[str, Any]:
    """Convert a normalized dataset to the portable ATLAS v1 envelope."""
    return {
        "schema_version": "1.0",
        "protocol": dataset.protocol,
        "nodes": [
            {
                "id": node.node_id,
                "protocol": node.protocol,
                "latitude": node.latitude,
                "longitude": node.longitude,
                "location_accuracy_m": node.location_accuracy_m,
                "confidence": node.confidence,
                "observed_at": node.observed_at,
            }
            for node in dataset.nodes
        ],
        "links": [
            {
                "source": link.source,
                "target": link.target,
                "quality": link.quality,
                "observed_at": link.observed_at,
            }
            for link in dataset.links
        ],
        "observations": [
            {
                "node_id": item.node_id,
                "received": item.received,
                "observed_at": item.observed_at,
                "source": item.source,
                "confidence": item.confidence,
                "kind": item.kind,
            }
            for item in dataset.observations
        ],
    }


def dataset_to_json(dataset: ImportedDataset, *, indent: int | None = 2) -> str:
    """Serialize a normalized dataset as deterministic JSON text."""
    return json.dumps(dataset_to_dict(dataset), indent=indent, sort_keys=True, ensure_ascii=False)
