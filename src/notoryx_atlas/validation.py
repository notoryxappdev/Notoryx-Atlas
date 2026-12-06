"""Cross-record integrity diagnostics for imported datasets."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from .adapters import ImportedDataset


@dataclass(frozen=True)
class IntegrityIssue:
    code: str
    message: str
    record_id: str | None = None


def validate_dataset(dataset: ImportedDataset) -> list[IntegrityIssue]:
    """Return non-mutating integrity findings in deterministic order.

    Findings cover duplicate node identifiers, links with unknown endpoints,
    self-links, and observations referencing unknown nodes. These are
    diagnostics, not automatic repairs.
    """
    issues: list[IntegrityIssue] = []
    counts = Counter(node.node_id for node in dataset.nodes)
    known = set(counts)

    for node_id in sorted(key for key, count in counts.items() if count > 1):
        issues.append(IntegrityIssue("duplicate_node_id", f"Node identifier {node_id!r} occurs {counts[node_id]} times.", node_id))

    for index, link in enumerate(dataset.links):
        if link.source == link.target:
            issues.append(IntegrityIssue("self_link", f"Link at index {index} connects a node to itself.", link.source))
        for endpoint in (link.source, link.target):
            if endpoint not in known:
                issues.append(IntegrityIssue("unknown_link_endpoint", f"Link at index {index} references unknown node {endpoint!r}.", endpoint))

    for observation in dataset.observations:
        if observation.node_id not in known:
            issues.append(IntegrityIssue("unknown_observation_node", f"Observation references unknown node {observation.node_id!r}.", observation.node_id))

    return issues
