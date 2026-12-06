"""Confidence-aware coverage metrics over supplied observations."""
from collections.abc import Iterable
from .models import Observation

def confidence_weighted_coverage(observations: Iterable[Observation]) -> float:
    """Return measured reception weighted by observation confidence."""
    received_weight = 0.0
    total_weight = 0.0
    for item in observations:
        if item.kind != "measured":
            continue
        total_weight += item.confidence
        if item.received:
            received_weight += item.confidence
    return received_weight / total_weight if total_weight else 0.0
