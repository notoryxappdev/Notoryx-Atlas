"""Compare normalized ATLAS dataset snapshots."""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass
from .adapters import ImportedDataset
from .models import Link, Observation

@dataclass(frozen=True)
class SnapshotDiff:
    added_node_ids: tuple[str, ...]
    removed_node_ids: tuple[str, ...]
    changed_node_ids: tuple[str, ...]
    added_links: tuple[Link, ...]
    removed_links: tuple[Link, ...]
    added_observations: tuple[Observation, ...]
    removed_observations: tuple[Observation, ...]

def diff_datasets(before: ImportedDataset, after: ImportedDataset) -> SnapshotDiff:
    """Return deterministic additions, removals, and changed node records.

    Nodes are matched by node_id. Links and observations are compared as
    multisets, preserving meaningful duplicate-record count changes.
    """
    old_nodes = {node.node_id: node for node in before.nodes}
    new_nodes = {node.node_id: node for node in after.nodes}
    if len(old_nodes) != len(before.nodes) or len(new_nodes) != len(after.nodes):
        raise ValueError("snapshot diff requires unique node_id values in each dataset")
    old_ids, new_ids = set(old_nodes), set(new_nodes)
    changed = tuple(sorted(key for key in old_ids & new_ids if old_nodes[key] != new_nodes[key]))
    def delta(old_items, new_items):
        old_counts, new_counts = Counter(old_items), Counter(new_items)
        added, removed = [], []
        for item in sorted(set(old_counts) | set(new_counts), key=repr):
            added.extend([item] * max(0, new_counts[item] - old_counts[item]))
            removed.extend([item] * max(0, old_counts[item] - new_counts[item]))
        return tuple(added), tuple(removed)
    added_links, removed_links = delta(before.links, after.links)
    added_obs, removed_obs = delta(before.observations, after.observations)
    return SnapshotDiff(
        added_node_ids=tuple(sorted(new_ids - old_ids)),
        removed_node_ids=tuple(sorted(old_ids - new_ids)),
        changed_node_ids=changed,
        added_links=added_links,
        removed_links=removed_links,
        added_observations=added_obs,
        removed_observations=removed_obs,
    )
