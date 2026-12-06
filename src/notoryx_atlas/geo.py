"""Geographic helpers for comparing known node coordinates.

These utilities measure straight-line surface distance only; they are not
radio propagation or terrain-aware coverage predictions.
"""
from __future__ import annotations

from math import asin, cos, radians, sin, sqrt
from collections.abc import Iterable

from .models import Node

_EARTH_RADIUS_M = 6_371_008.8


def haversine_distance_m(latitude_a: float, longitude_a: float, latitude_b: float, longitude_b: float) -> float:
    """Return great-circle distance in metres between two WGS84 coordinates."""
    for latitude, longitude in ((latitude_a, longitude_a), (latitude_b, longitude_b)):
        if not -90 <= latitude <= 90:
            raise ValueError("latitude must be between -90 and 90")
        if not -180 <= longitude <= 180:
            raise ValueError("longitude must be between -180 and 180")
    lat1, lat2 = radians(latitude_a), radians(latitude_b)
    dlat = lat2 - lat1
    dlon = radians(longitude_b - longitude_a)
    value = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * _EARTH_RADIUS_M * asin(min(1.0, sqrt(value)))


def nodes_within_radius(nodes: Iterable[Node], latitude: float, longitude: float, radius_m: float) -> list[tuple[Node, float]]:
    """Return located nodes within radius, sorted nearest first.

    Nodes without coordinates are skipped. The returned distance is metres.
    """
    if radius_m < 0:
        raise ValueError("radius_m cannot be negative")
    matches = []
    for node in nodes:
        if node.latitude is None or node.longitude is None:
            continue
        distance = haversine_distance_m(latitude, longitude, node.latitude, node.longitude)
        if distance <= radius_m:
            matches.append((node, distance))
    return sorted(matches, key=lambda item: (item[1], item[0].node_id))
