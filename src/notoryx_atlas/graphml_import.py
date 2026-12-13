"""GraphML import for normalized ATLAS topology."""
from __future__ import annotations

from collections.abc import Mapping
from xml.etree import ElementTree as ET

from .adapters import ImportedDataset
from .models import Link, Node

_NS = "http://graphml.graphdrawing.org/xmlns"
_EPOCH = "1970-01-01T00:00:00Z"


def _tag(name: str) -> str:
    return f"{{{_NS}}}{name}"


def dataset_from_graphml(value: str | bytes) -> ImportedDataset:
    """Import a GraphML graph into normalized ATLAS nodes and links.

    GraphML key IDs are resolved through their declared attr.name values.
    Only undirected graphs are accepted. Missing node protocol defaults to
    'graphml'; missing node/link timestamps use the Unix epoch sentinel to
    make the absence explicit and deterministic. GraphML carries no ATLAS
    observations, so the returned observation collection is empty.
    """
    if not isinstance(value, (str, bytes)):
        raise ValueError("GraphML input must be XML text or bytes")
    try:
        root = ET.fromstring(value)
    except ET.ParseError as exc:
        raise ValueError(f"invalid GraphML XML: {exc}") from exc
    if root.tag != _tag("graphml"):
        raise ValueError("root element must be GraphML in the standard namespace")

    key_names: dict[str, str] = {}
    for key in root.findall(_tag("key")):
        key_id = key.get("id")
        name = key.get("attr.name")
        if key_id and name:
            key_names[key_id] = name

    graphs = root.findall(_tag("graph"))
    if len(graphs) != 1:
        raise ValueError("GraphML input must contain exactly one graph")
    graph = graphs[0]
    if graph.get("edgedefault") != "undirected":
        raise ValueError("only undirected GraphML graphs are supported")

    def data_values(element: ET.Element) -> dict[str, str]:
        values: dict[str, str] = {}
        for data in element.findall(_tag("data")):
            key_id = data.get("key")
            name = key_names.get(key_id or "")
            if name is not None:
                values[name] = data.text or ""
        return values

    nodes: list[Node] = []
    node_ids: set[str] = set()
    for element in graph.findall(_tag("node")):
        node_id = element.get("id")
        if not node_id or not node_id.strip():
            raise ValueError("every GraphML node requires a non-empty id")
        if node_id in node_ids:
            raise ValueError(f"duplicate GraphML node id: {node_id!r}")
        node_ids.add(node_id)
        values = data_values(element)
        try:
            latitude = float(values["latitude"]) if values.get("latitude") else None
            longitude = float(values["longitude"]) if values.get("longitude") else None
            confidence = float(values.get("confidence", "1.0"))
        except ValueError as exc:
            raise ValueError(f"invalid numeric metadata for node {node_id!r}") from exc
        nodes.append(Node(
            node_id=node_id,
            protocol=values.get("protocol") or "graphml",
            latitude=latitude,
            longitude=longitude,
            location_accuracy_m=None,
            confidence=confidence,
            observed_at=values.get("observed_at") or _EPOCH,
        ))

    links: list[Link] = []
    for index, element in enumerate(graph.findall(_tag("edge"))):
        source, target = element.get("source"), element.get("target")
        if not source or not target:
            raise ValueError(f"GraphML edge at index {index} requires source and target")
        if source not in node_ids or target not in node_ids:
            raise ValueError(f"GraphML edge at index {index} references an unknown node")
        values = data_values(element)
        try:
            quality = float(values["quality"]) if values.get("quality") else None
        except ValueError as exc:
            raise ValueError(f"invalid quality metadata for edge at index {index}") from exc
        links.append(Link(
            source=source,
            target=target,
            observed_at=values.get("observed_at") or _EPOCH,
            quality=quality,
        ))

    protocols = {node.protocol for node in nodes}
    protocol = next(iter(protocols)) if len(protocols) == 1 else ("mixed" if protocols else "graphml")
    return ImportedDataset(protocol, tuple(nodes), tuple(links), ())
