"""GeoJSON export for normalized ATLAS datasets."""
from __future__ import annotations

import json
from typing import Any

from .adapters import ImportedDataset


def dataset_to_geojson_dict(dataset: ImportedDataset) -> dict[str, Any]:
    """Build a GeoJSON FeatureCollection from records with known coordinates.

    Nodes without coordinates are omitted. Links are exported as LineStrings
    only when both endpoint nodes have coordinates.
    """
    coordinates = {
        node.node_id: [node.longitude, node.latitude]
        for node in dataset.nodes
        if node.latitude is not None and node.longitude is not None
    }
    features: list[dict[str, Any]] = []
    for node in sorted(dataset.nodes, key=lambda item: item.node_id):
        point = coordinates.get(node.node_id)
        if point is None:
            continue
        features.append({
            "type": "Feature",
            "id": node.node_id,
            "geometry": {"type": "Point", "coordinates": point},
            "properties": {
                "feature_type": "node",
                "node_id": node.node_id,
                "protocol": node.protocol,
                "location_accuracy_m": node.location_accuracy_m,
                "confidence": node.confidence,
                "observed_at": node.observed_at,
            },
        })
    for index, link in enumerate(dataset.links):
        if link.source not in coordinates or link.target not in coordinates:
            continue
        features.append({
            "type": "Feature",
            "id": f"link-{index}",
            "geometry": {
                "type": "LineString",
                "coordinates": [coordinates[link.source], coordinates[link.target]],
            },
            "properties": {
                "feature_type": "link",
                "source": link.source,
                "target": link.target,
                "quality": link.quality,
                "observed_at": link.observed_at,
            },
        })
    return {
        "type": "FeatureCollection",
        "properties": {"schema_version": "1.0", "protocol": dataset.protocol},
        "features": features,
    }


def dataset_to_geojson(dataset: ImportedDataset, *, indent: int | None = 2) -> str:
    """Serialize an ATLAS dataset as deterministic GeoJSON text."""
    return json.dumps(dataset_to_geojson_dict(dataset), indent=indent, sort_keys=True, ensure_ascii=False)
