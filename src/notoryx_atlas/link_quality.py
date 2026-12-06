"""Descriptive summaries of quality values on supplied topology links."""
from __future__ import annotations
from dataclasses import dataclass
from .models import Link, Node

@dataclass(frozen=True)
class LinkQualitySummary:
    link_count: int
    mean_quality: float
    minimum_quality: float
    maximum_quality: float

def link_quality_by_node(nodes: list[Node], links: list[Link]) -> dict[str, LinkQualitySummary]:
    """Summarize non-null quality values on valid links incident to each node."""
    known = {node.node_id for node in nodes}
    values = {node_id: [] for node_id in known}
    for link in links:
        if link.source not in known or link.target not in known or link.source == link.target or link.quality is None:
            continue
        values[link.source].append(link.quality)
        values[link.target].append(link.quality)
    result = {}
    for node_id in sorted(values):
        samples = values[node_id]
        if samples:
            result[node_id] = LinkQualitySummary(len(samples), sum(samples) / len(samples), min(samples), max(samples))
    return result
