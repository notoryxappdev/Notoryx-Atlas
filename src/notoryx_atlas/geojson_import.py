"""Import the GeoJSON FeatureCollection emitted by ATLAS."""
from __future__ import annotations
import json
from collections.abc import Mapping
from .adapters import ImportedDataset
from .models import Link, Node

def dataset_from_geojson(value: str | bytes | Mapping) -> ImportedDataset:
    """Reconstruct nodes and links from an ATLAS GeoJSON export.

    GeoJSON exports do not contain observation records, so observations are
    empty on import. Only Point node features and LineString link features
    with ATLAS properties are accepted.
    """
    if isinstance(value, (str, bytes)):
        try:
            value = json.loads(value)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"invalid GeoJSON: {exc}") from exc
    if not isinstance(value, Mapping) or value.get("type") != "FeatureCollection":
        raise ValueError("GeoJSON root must be a FeatureCollection")
    metadata = value.get("properties") or {}
    if not isinstance(metadata, Mapping):
        raise ValueError("FeatureCollection properties must be an object")
    protocol = metadata.get("protocol", "unknown")
    if not isinstance(protocol, str) or not protocol.strip():
        raise ValueError("protocol must be a non-empty string")
    features = value.get("features")
    if not isinstance(features, list):
        raise ValueError("FeatureCollection features must be an array")
    nodes = {}
    links = []
    for index, feature in enumerate(features):
        if not isinstance(feature, Mapping) or feature.get("type") != "Feature":
            raise ValueError(f"feature at index {index} must be a Feature object")
        props = feature.get("properties") or {}
        geometry = feature.get("geometry")
        if not isinstance(props, Mapping) or not isinstance(geometry, Mapping):
            raise ValueError(f"feature at index {index} needs properties and geometry objects")
        kind = props.get("feature_type")
        coordinates = geometry.get("coordinates")
        if kind == "node":
            if geometry.get("type") != "Point" or not isinstance(coordinates, list) or len(coordinates) < 2:
                raise ValueError(f"node feature at index {index} must have Point coordinates")
            node_id = props.get("node_id", feature.get("id"))
            if not isinstance(node_id, str) or not node_id.strip():
                raise ValueError(f"node feature at index {index} is missing node_id")
            if node_id in nodes:
                raise ValueError(f"duplicate node feature: {node_id}")
            nodes[node_id] = Node(
                node_id=node_id,
                protocol=props.get("protocol", protocol),
                latitude=coordinates[1],
                longitude=coordinates[0],
                location_accuracy_m=props.get("location_accuracy_m"),
                confidence=props.get("confidence", 1.0),
                observed_at=props.get("observed_at"),
            )
        elif kind == "link":
            if geometry.get("type") != "LineString" or not isinstance(coordinates, list) or len(coordinates) != 2:
                raise ValueError(f"link feature at index {index} must have a two-point LineString")
            source, target = props.get("source"), props.get("target")
            if not isinstance(source, str) or not isinstance(target, str):
                raise ValueError(f"link feature at index {index} needs source and target")
            links.append(Link(source, target, props.get("observed_at"), props.get("quality")))
        else:
            raise ValueError(f"unsupported ATLAS feature_type at index {index}: {kind!r}")
    return ImportedDataset(protocol, tuple(nodes[key] for key in sorted(nodes)), tuple(links), ())
