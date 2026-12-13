"""Radius classification that accounts for reported coordinate accuracy."""
from __future__ import annotations

from dataclasses import dataclass

from .geo import haversine_distance_m
from .models import Node


@dataclass(frozen=True)
class RadiusClassification:
    definitely_inside_node_ids: tuple[str, ...]
    definitely_outside_node_ids: tuple[str, ...]
    indeterminate_node_ids: tuple[str, ...]
    unlocated_node_ids: tuple[str, ...]


def classify_nodes_by_radius(
    nodes: list[Node], latitude: float, longitude: float, radius_m: float
) -> RadiusClassification:
    """Classify node locations relative to a radius using accuracy bounds.

    A node is definitely inside when distance + reported accuracy is within
    the radius, and definitely outside when distance - accuracy exceeds it.
    Missing accuracy is indeterminate; nodes without coordinates are listed
    separately. This uses straight-line distance and reported accuracy only.
    """
    if isinstance(radius_m, bool) or not isinstance(radius_m, (int, float)) or radius_m < 0:
        raise ValueError("radius_m must be a non-negative number")
    # Validate the reference coordinate even when there are no located nodes.
    haversine_distance_m(latitude, longitude, latitude, longitude)
    inside: list[str] = []
    outside: list[str] = []
    indeterminate: list[str] = []
    unlocated: list[str] = []
    for node in nodes:
        if node.latitude is None or node.longitude is None:
            unlocated.append(node.node_id)
            continue
        if node.location_accuracy_m is None:
            indeterminate.append(node.node_id)
            continue
        distance = haversine_distance_m(latitude, longitude, node.latitude, node.longitude)
        accuracy = node.location_accuracy_m
        if distance + accuracy <= radius_m:
            inside.append(node.node_id)
        elif distance - accuracy > radius_m:
            outside.append(node.node_id)
        else:
            indeterminate.append(node.node_id)
    return RadiusClassification(
        tuple(sorted(inside)), tuple(sorted(outside)),
        tuple(sorted(indeterminate)), tuple(sorted(unlocated)),
    )
