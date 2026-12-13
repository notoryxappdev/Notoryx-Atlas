"""KML 2.2 import for normalized ATLAS nodes and links."""
from __future__ import annotations

from xml.etree import ElementTree as ET

from .adapters import ImportedDataset
from .models import Link, Node

_NS = "http://www.opengis.net/kml/2.2"
_EPOCH = "1970-01-01T00:00:00Z"


def _tag(name: str) -> str:
    return f"{{{_NS}}}{name}"


def _extended_data(placemark: ET.Element) -> dict[str, str]:
    values: dict[str, str] = {}
    for item in placemark.findall(f".//{_tag('Data')}"):
        name = item.get("name")
        value = item.find(_tag("value"))
        if name:
            values[name] = "" if value is None or value.text is None else value.text
    return values


def _coordinates(element: ET.Element) -> tuple[float, float]:
    coordinate = element.find(f".//{_tag('coordinates')}")
    if coordinate is None or not coordinate.text:
        raise ValueError("KML geometry requires coordinates")
    parts = coordinate.text.strip().split()[0].split(",")
    if len(parts) < 2:
        raise ValueError("KML coordinate must contain longitude and latitude")
    try:
        longitude, latitude = float(parts[0]), float(parts[1])
    except ValueError as exc:
        raise ValueError("KML coordinate contains invalid numbers") from exc
    return latitude, longitude


def dataset_from_kml(value: str | bytes) -> ImportedDataset:
    """Import KML Point placemarks as nodes and LineString placemarks as links.

    Node placemarks use their name as node ID. Link placemarks must include
    ExtendedData fields named source and target. Missing source timestamps use
    the explicit Unix epoch sentinel; KML observations are not imported.
    """
    if not isinstance(value, (str, bytes)):
        raise ValueError("KML input must be XML text or bytes")
    try:
        root = ET.fromstring(value)
    except ET.ParseError as exc:
        raise ValueError(f"invalid KML XML: {exc}") from exc
    if root.tag != _tag("kml"):
        raise ValueError("root element must be KML 2.2 in the standard namespace")

    nodes: list[Node] = []
    pending_links: list[tuple[str, str, str, float | None]] = []
    node_ids: set[str] = set()
    for placemark in root.findall(f".//{_tag('Placemark')}"):
        name_element = placemark.find(_tag("name"))
        name = "" if name_element is None or name_element.text is None else name_element.text.strip()
        values = _extended_data(placemark)
        point = placemark.find(_tag("Point"))
        line = placemark.find(_tag("LineString"))
        if point is not None and line is not None:
            raise ValueError("a KML placemark cannot contain both Point and LineString geometry")
        if point is not None:
            if not name:
                raise ValueError("KML node placemark requires a non-empty name")
            if name in node_ids:
                raise ValueError(f"duplicate KML node ID: {name!r}")
            node_ids.add(name)
            latitude, longitude = _coordinates(point)
            try:
                confidence = float(values.get("confidence", "1.0"))
                accuracy = float(values["location_accuracy_m"]) if values.get("location_accuracy_m") else None
            except ValueError as exc:
                raise ValueError(f"invalid numeric metadata for KML node {name!r}") from exc
            nodes.append(Node(
                node_id=name,
                protocol=values.get("protocol") or "kml",
                latitude=latitude,
                longitude=longitude,
                location_accuracy_m=accuracy,
                confidence=confidence,
                observed_at=values.get("observed_at") or _EPOCH,
            ))
        elif line is not None:
            source, target = values.get("source"), values.get("target")
            if not source or not target:
                raise ValueError("KML LineString placemark requires source and target ExtendedData")
            try:
                quality = float(values["quality"]) if values.get("quality") else None
            except ValueError as exc:
                raise ValueError("invalid numeric quality on KML link") from exc
            pending_links.append((source, target, values.get("observed_at") or _EPOCH, quality))

    links: list[Link] = []
    for source, target, observed_at, quality in pending_links:
        if source not in node_ids or target not in node_ids:
            raise ValueError("KML link references an unknown node")
        links.append(Link(source, target, observed_at, quality))

    protocols = {node.protocol for node in nodes}
    protocol = next(iter(protocols)) if len(protocols) == 1 else ("mixed" if protocols else "kml")
    return ImportedDataset(protocol, tuple(nodes), tuple(links), ())
