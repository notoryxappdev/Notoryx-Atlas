"""Geographic bounding-box filters for known node coordinates."""
from collections.abc import Iterable
from .models import Node

def nodes_in_bounds(nodes: Iterable[Node], south: float, west: float, north: float, east: float) -> list[Node]:
    """Return located nodes inside an inclusive WGS84 bounding box."""
    if not -90 <= south <= 90 or not -90 <= north <= 90:
        raise ValueError("latitude bounds must be between -90 and 90")
    if south > north:
        raise ValueError("south must not exceed north")
    if not -180 <= west <= 180 or not -180 <= east <= 180:
        raise ValueError("longitude bounds must be between -180 and 180")
    matches = []
    for node in nodes:
        if node.latitude is None or node.longitude is None:
            continue
        in_latitude = south <= node.latitude <= north
        in_longitude = west <= node.longitude <= east if west <= east else node.longitude >= west or node.longitude <= east
        if in_latitude and in_longitude:
            matches.append(node)
    return matches
