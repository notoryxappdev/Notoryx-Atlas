"""Structural impact analysis for a hypothetical single-link outage."""
from __future__ import annotations
from dataclasses import dataclass
from itertools import combinations
from .models import Link, Node
from .topology import connected_components

@dataclass(frozen=True)
class LinkFailureImpact:
    link_index: int
    source: str
    target: str
    baseline_component_count: int
    post_failure_component_count: int
    separated_pair_count: int
    resulting_components: tuple[tuple[str, ...], ...]

def analyze_link_failure(nodes: list[Node], links: list[Link], link_index: int) -> LinkFailureImpact:
    """Describe fragmentation after removing exactly one supplied link record.

    Using a record index makes parallel links distinguishable. If a duplicate
    record still connects the endpoints, removing only one copy may have no
    structural impact.
    """
    if isinstance(link_index, bool) or not isinstance(link_index, int) or not 0 <= link_index < len(links):
        raise ValueError("link_index must identify an existing link record")
    failed = links[link_index]
    baseline = connected_components(nodes, links)
    remaining = links[:link_index] + links[link_index + 1:]
    after = connected_components(nodes, remaining)
    after_by_node = {node_id: index for index, component in enumerate(after) for node_id in component}
    separated = 0
    for component in baseline:
        for left, right in combinations(sorted(component), 2):
            if after_by_node.get(left) != after_by_node.get(right):
                separated += 1
    return LinkFailureImpact(
        link_index=link_index,
        source=failed.source,
        target=failed.target,
        baseline_component_count=len(baseline),
        post_failure_component_count=len(after),
        separated_pair_count=separated,
        resulting_components=tuple(sorted(tuple(sorted(component)) for component in after)),
    )
