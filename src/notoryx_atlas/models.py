from dataclasses import dataclass
from typing import Literal


def _require_text(value: str, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")


def _require_unit_interval(value: float, field: str) -> None:
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{field} must be between 0 and 1")


@dataclass(frozen=True)
class Node:
    node_id: str
    protocol: str
    latitude: float | None
    longitude: float | None
    location_accuracy_m: float | None
    confidence: float
    observed_at: str

    def __post_init__(self) -> None:
        _require_text(self.node_id, "node_id")
        _require_text(self.protocol, "protocol")
        _require_text(self.observed_at, "observed_at")
        _require_unit_interval(self.confidence, "confidence")
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("latitude and longitude must be provided together")
        if self.latitude is not None and not -90 <= self.latitude <= 90:
            raise ValueError("latitude must be between -90 and 90")
        if self.longitude is not None and not -180 <= self.longitude <= 180:
            raise ValueError("longitude must be between -180 and 180")
        if self.location_accuracy_m is not None and self.location_accuracy_m < 0:
            raise ValueError("location_accuracy_m cannot be negative")


@dataclass(frozen=True)
class Link:
    source: str
    target: str
    observed_at: str
    quality: float | None = None

    def __post_init__(self) -> None:
        _require_text(self.source, "source")
        _require_text(self.target, "target")
        _require_text(self.observed_at, "observed_at")
        if self.quality is not None:
            _require_unit_interval(self.quality, "quality")


@dataclass(frozen=True)
class Observation:
    node_id: str
    received: bool
    observed_at: str
    source: str
    confidence: float
    kind: Literal["measured", "inferred", "predicted"]

    def __post_init__(self) -> None:
        _require_text(self.node_id, "node_id")
        _require_text(self.observed_at, "observed_at")
        _require_text(self.source, "source")
        _require_unit_interval(self.confidence, "confidence")
        if self.kind not in {"measured", "inferred", "predicted"}:
            raise ValueError("kind must be measured, inferred, or predicted")
