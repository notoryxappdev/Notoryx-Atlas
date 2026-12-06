"""Deterministic merging for normalized ATLAS datasets."""
from __future__ import annotations
from .adapters import ImportedDataset

def merge_datasets(datasets, duplicate_policy: str = "error") -> ImportedDataset:
    """Merge datasets while making duplicate-record handling explicit.

    Node conflicts are keyed by node_id. Links and observations are deduplicated
    by full immutable record value. Policies are error, first, or last.
    """
    if duplicate_policy not in {"error", "first", "last"}:
        raise ValueError("duplicate_policy must be 'error', 'first', or 'last'")
    items = tuple(datasets)
    if not items:
        raise ValueError("at least one dataset is required")
    protocols = {item.protocol for item in items}
    protocol = next(iter(protocols)) if len(protocols) == 1 else "mixed"
    nodes = {}
    links = {}
    observations = {}
    def insert(target, key, value, label):
        if key not in target:
            target[key] = value
        elif target[key] != value:
            if duplicate_policy == "error":
                raise ValueError(f"conflicting {label}: {key}")
            if duplicate_policy == "last":
                target[key] = value
    for dataset in items:
        for node in dataset.nodes:
            insert(nodes, node.node_id, node, "node")
        for link in dataset.links:
            insert(links, link, link, "link")
        for observation in dataset.observations:
            insert(observations, observation, observation, "observation")
    return ImportedDataset(protocol, tuple(nodes.values()), tuple(links.values()), tuple(observations.values()))
