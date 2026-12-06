"""Degree-grid aggregation of measured coverage observations."""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass
from .models import Node, Observation

@dataclass(frozen=True)
class CoverageCell:
    latitude_index: int
    longitude_index: int
    node_count: int
    observation_count: int
    received_count: int
    success_ratio: float

    @property
    def south(self) -> float:
        return self.latitude_index * self.cell_size

    @property
    def west(self) -> float:
        return self.longitude_index * self.cell_size

    cell_size: float = 0.0

def aggregate_measured_coverage(nodes, observations, cell_size: float = 0.01) -> tuple[CoverageCell, ...]:
    """Aggregate measured observations into fixed-degree cells.

    This is a geographic binning operation, not a distance-corrected grid or
    an RF coverage prediction. Nodes without coordinates are omitted.
    """
    if isinstance(cell_size, bool) or not isinstance(cell_size, (int, float)) or not 0 < cell_size <= 180:
        raise ValueError("cell_size must be greater than 0 and at most 180 degrees")
    by_id = {node.node_id: node for node in nodes}
    buckets = defaultdict(lambda: {"nodes": set(), "total": 0, "received": 0})
    for observation in observations:
        if observation.kind != "measured":
            continue
        node = by_id.get(observation.node_id)
        if node is None or node.latitude is None:
            continue
        lat_idx = int((node.latitude + 90) // cell_size)
        lon_idx = int((node.longitude + 180) // cell_size)
        bucket = buckets[(lat_idx, lon_idx)]
        bucket["nodes"].add(node.node_id)
        bucket["total"] += 1
        bucket["received"] += int(observation.received)
    cells = []
    for (lat_idx, lon_idx), data in sorted(buckets.items()):
        cells.append(CoverageCell(lat_idx, lon_idx, len(data["nodes"]), data["total"], data["received"], data["received"] / data["total"], float(cell_size)))
    return tuple(cells)
