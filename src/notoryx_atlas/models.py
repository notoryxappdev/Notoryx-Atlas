from dataclasses import dataclass
from typing import Literal

@dataclass(frozen=True)
class Node:
    node_id: str
    protocol: str
    latitude: float | None
    longitude: float | None
    location_accuracy_m: float | None
    confidence: float
    observed_at: str

@dataclass(frozen=True)
class Link:
    source: str
    target: str
    observed_at: str
    quality: float | None = None

@dataclass(frozen=True)
class Observation:
    node_id: str
    received: bool
    observed_at: str
    source: str
    confidence: float
    kind: Literal["measured", "inferred", "predicted"]
