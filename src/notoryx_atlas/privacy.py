"""Privacy helpers for reducing published node-coordinate precision."""
from collections.abc import Iterable
from dataclasses import replace
from .models import Node

def redact_node_locations(nodes: Iterable[Node], precision: int = 2) -> list[Node]:
    """Return copied nodes with coordinates rounded to precision decimals."""
    if isinstance(precision, bool) or not isinstance(precision, int) or not 0 <= precision <= 6:
        raise ValueError("precision must be an integer between 0 and 6")
    redacted = []
    for node in nodes:
        if node.latitude is None or node.longitude is None:
            redacted.append(node)
        else:
            redacted.append(replace(node, latitude=round(node.latitude, precision), longitude=round(node.longitude, precision)))
    return redacted
