"""Import ATLAS normalized CSV exports."""
from __future__ import annotations
import csv
from io import StringIO
from .adapters import ImportedDataset
from .models import Link, Node, Observation

def _rows(value: str, required: set[str]) -> list[dict[str, str]]:
    if not isinstance(value, str):
        raise ValueError("CSV input must be text")
    reader = csv.DictReader(StringIO(value))
    if reader.fieldnames is None or not required.issubset(reader.fieldnames):
        missing = required - set(reader.fieldnames or ())
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")
    return [dict(row) for row in reader]

def _number(value: str, field: str, optional: bool = False):
    if value == "" and optional:
        return None
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be numeric") from exc

def _required(value: str, field: str) -> str:
    if not value or not value.strip():
        raise ValueError(f"{field} must not be empty")
    return value

def nodes_from_csv(value: str, protocol: str = "unknown") -> tuple[Node, ...]:
    required = {"node_id","protocol","latitude","longitude","location_accuracy_m","confidence","observed_at"}
    return tuple(Node(
        node_id=_required(r["node_id"], "node_id"),
        protocol=_required(r["protocol"] or protocol, "protocol"),
        latitude=_number(r["latitude"], "latitude", True),
        longitude=_number(r["longitude"], "longitude", True),
        location_accuracy_m=_number(r["location_accuracy_m"], "location_accuracy_m", True),
        confidence=_number(r["confidence"], "confidence"),
        observed_at=_required(r["observed_at"], "observed_at"),
    ) for r in _rows(value, required))

def links_from_csv(value: str) -> tuple[Link, ...]:
    required = {"source","target","quality","observed_at"}
    return tuple(Link(
        source=_required(r["source"], "source"),
        target=_required(r["target"], "target"),
        quality=_number(r["quality"], "quality", True),
        observed_at=_required(r["observed_at"], "observed_at"),
    ) for r in _rows(value, required))

def observations_from_csv(value: str) -> tuple[Observation, ...]:
    required = {"node_id","received","observed_at","source","confidence","kind"}
    result = []
    for r in _rows(value, required):
        raw = r["received"].strip().lower()
        if raw not in {"true","false"}:
            raise ValueError("received must be 'True' or 'False'")
        result.append(Observation(
            node_id=_required(r["node_id"], "node_id"),
            received=raw == "true",
            observed_at=_required(r["observed_at"], "observed_at"),
            source=_required(r["source"], "source"),
            confidence=_number(r["confidence"], "confidence"),
            kind=_required(r["kind"], "kind"),
        ))
    return tuple(result)

def dataset_from_csv(nodes: str, links: str, observations: str, protocol: str = "unknown") -> ImportedDataset:
    """Build a normalized dataset from the three ATLAS CSV export sections."""
    return ImportedDataset(protocol, nodes_from_csv(nodes, protocol), links_from_csv(links), observations_from_csv(observations))
