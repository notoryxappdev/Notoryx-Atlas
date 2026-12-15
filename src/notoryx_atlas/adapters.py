"""JSON import adapters for MeshCore and Meshtastic interchange payloads.

These adapters normalize documented ATLAS interchange envelopes and common
field aliases. They do not connect to radios or claim to parse every native
application export format.
"""
from __future__ import annotations

import json
import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .models import Link, Node, Observation


@dataclass(frozen=True)
class ImportedDataset:
    protocol: str
    nodes: tuple[Node, ...]
    links: tuple[Link, ...]
    observations: tuple[Observation, ...]


def _payload(value: str | bytes | Mapping[str, Any]) -> Mapping[str, Any]:
    if isinstance(value, (str, bytes)):
        try:
            value = json.loads(value)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"invalid JSON payload: {exc}") from exc
    if not isinstance(value, Mapping):
        raise ValueError("payload root must be a JSON object")
    return value


def _records(value: Any, field: str) -> list[dict[str, Any]]:
    if value is None:
        return []
    if isinstance(value, list):
        records = value
    elif isinstance(value, Mapping):
        records = [
            ({"id": key, **record} if isinstance(record, Mapping) and not any(
                name in record for name in ("id", "node_id", "nodeId", "num", "nodeNum")
            ) else record)
            for key, record in value.items()
        ]
    else:
        raise ValueError(f"{field} must be an array or object keyed by record ID")
    if not all(isinstance(item, Mapping) for item in records):
        raise ValueError(f"every {field} entry must be an object")
    return [dict(item) for item in records]


def _first(record: Mapping[str, Any], *names: str) -> Any:
    for name in names:
        if name in record and record[name] is not None:
            return record[name]
    return None


def _timestamp(record: Mapping[str, Any], root_timestamp: Any) -> str:
    value = _first(record, "observed_at", "timestamp", "lastHeard", "last_heard")
    if value is None:
        value = root_timestamp
    if not isinstance(value, str) or not value.strip():
        raise ValueError("each imported record needs a string timestamp or root observed_at")
    return value


def _number(value: Any, field: str, *, optional: bool = False) -> float | None:
    if value is None and optional:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a number")
    try:
        number = float(value)
    except OverflowError:
        number = math.inf
    if not math.isfinite(number):
        raise ValueError(f"{field} must be a finite number")
    return number


def _node(record: Mapping[str, Any], protocol: str, root_timestamp: Any) -> Node:
    user = record.get("user") if isinstance(record.get("user"), Mapping) else {}
    position = record.get("position") if isinstance(record.get("position"), Mapping) else {}
    node_id = _first(record, "node_id", "nodeId", "id", "num", "nodeNum", "public_key", "publicKey")
    if node_id is None:
        node_id = _first(user, "id")
    if node_id is None or not str(node_id).strip():
        raise ValueError("node record is missing node_id/id")
    latitude = _first(record, "latitude", "lat")
    longitude = _first(record, "longitude", "lon", "lng", "long")
    if latitude is None:
        latitude = _first(position, "latitude", "lat")
    if longitude is None:
        longitude = _first(position, "longitude", "lon", "lng", "long")
    accuracy = _first(record, "location_accuracy_m", "accuracy", "accuracy_m")
    confidence = _number(_first(record, "confidence"), "node confidence", optional=True)
    return Node(
        node_id=str(node_id),
        protocol=protocol,
        latitude=_number(latitude, "latitude", optional=True),
        longitude=_number(longitude, "longitude", optional=True),
        location_accuracy_m=_number(accuracy, "location_accuracy_m", optional=True),
        confidence=1.0 if confidence is None else confidence,
        observed_at=_timestamp(record, root_timestamp),
    )


def _link(record: Mapping[str, Any], root_timestamp: Any) -> Link:
    source = _first(record, "source", "from", "source_id", "from_id")
    target = _first(record, "target", "to", "target_id", "to_id")
    if source is None or target is None:
        raise ValueError("link record requires source/from and target/to")
    quality = _number(_first(record, "quality", "link_quality"), "link quality", optional=True)
    return Link(str(source), str(target), _timestamp(record, root_timestamp), quality)


def _observation(record: Mapping[str, Any], root_timestamp: Any) -> Observation:
    node_id = _first(record, "node_id", "nodeId", "id")
    received = _first(record, "received", "success", "heard")
    source = _first(record, "source", "collector", "origin")
    kind = _first(record, "kind", "type")
    confidence = _number(_first(record, "confidence"), "observation confidence", optional=True)
    if node_id is None or not isinstance(received, bool) or not isinstance(source, str) or not source.strip():
        raise ValueError("observation requires node_id, boolean received, and non-empty source")
    if kind is None:
        kind = "measured"
    return Observation(
        node_id=str(node_id),
        received=received,
        observed_at=_timestamp(record, root_timestamp),
        source=source,
        confidence=1.0 if confidence is None else confidence,
        kind=kind,
    )


def _import(value: str | bytes | Mapping[str, Any], protocol: str) -> ImportedDataset:
    root = _payload(value)
    root_timestamp = _first(root, "observed_at", "timestamp", "generated_at")
    nodes = _records(_first(root, "nodes", "contacts"), "nodes")
    links = _records(_first(root, "links", "edges"), "links")
    observations = _records(_first(root, "observations", "telemetry"), "observations")
    return ImportedDataset(
        protocol=protocol,
        nodes=tuple(_node(item, protocol, root_timestamp) for item in nodes),
        links=tuple(_link(item, root_timestamp) for item in links),
        observations=tuple(_observation(item, root_timestamp) for item in observations),
    )


def import_meshtastic(value: str | bytes | Mapping[str, Any]) -> ImportedDataset:
    """Import a Meshtastic-oriented ATLAS JSON envelope."""
    return _import(value, "meshtastic")


def import_meshcore(value: str | bytes | Mapping[str, Any]) -> ImportedDataset:
    """Import a MeshCore-oriented ATLAS JSON envelope."""
    return _import(value, "meshcore")
