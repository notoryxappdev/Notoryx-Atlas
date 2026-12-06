"""Deterministic CSV exports for normalized ATLAS datasets."""
from __future__ import annotations
import csv
from io import StringIO
from .adapters import ImportedDataset

def _render(headers, rows):
    stream = StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(headers)
    writer.writerows(rows)
    return stream.getvalue()

def nodes_to_csv(dataset: ImportedDataset) -> str:
    """Export normalized nodes sorted by node ID."""
    rows = [(n.node_id, n.protocol, n.latitude, n.longitude, n.location_accuracy_m, n.confidence, n.observed_at) for n in sorted(dataset.nodes, key=lambda x: x.node_id)]
    return _render(("node_id","protocol","latitude","longitude","location_accuracy_m","confidence","observed_at"), rows)

def links_to_csv(dataset: ImportedDataset) -> str:
    """Export normalized links in input order."""
    rows = [(x.source, x.target, x.quality, x.observed_at) for x in dataset.links]
    return _render(("source","target","quality","observed_at"), rows)

def observations_to_csv(dataset: ImportedDataset) -> str:
    """Export normalized observations in input order."""
    rows = [(x.node_id, x.received, x.observed_at, x.source, x.confidence, x.kind) for x in dataset.observations]
    return _render(("node_id","received","observed_at","source","confidence","kind"), rows)
