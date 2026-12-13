"""Deterministic GraphML export for normalized ATLAS topology."""
from __future__ import annotations
from xml.etree import ElementTree as ET
from .adapters import ImportedDataset

_NS = "http://graphml.graphdrawing.org/xmlns"
ET.register_namespace("", _NS)

def _tag(name: str) -> str:
    return f"{{{_NS}}}{name}"

def dataset_to_graphml(dataset: ImportedDataset) -> str:
    """Serialize nodes and links to GraphML with available node/link metadata.

    Observations are not represented in this topology export. Node IDs must be
    unique and every exported link endpoint must identify an exported node.
    """
    node_ids = [node.node_id for node in dataset.nodes]
    if len(node_ids) != len(set(node_ids)):
        raise ValueError("GraphML export requires unique node identifiers")
    known = set(node_ids)
    for link in dataset.links:
        if link.source not in known or link.target not in known:
            raise ValueError("GraphML export requires links to reference known nodes")

    root = ET.Element(_tag("graphml"))
    keys = [
        ("n_protocol", "node", "protocol", "string"),
        ("n_latitude", "node", "latitude", "double"),
        ("n_longitude", "node", "longitude", "double"),
        ("n_confidence", "node", "confidence", "double"),
        ("n_observed_at", "node", "observed_at", "string"),
        ("e_quality", "edge", "quality", "double"),
        ("e_observed_at", "edge", "observed_at", "string"),
    ]
    for key_id, scope, name, kind in keys:
        ET.SubElement(root, _tag("key"), {"id": key_id, "for": scope, "attr.name": name, "attr.type": kind})
    graph = ET.SubElement(root, _tag("graph"), {"id": "ATLAS", "edgedefault": "undirected"})
    for node in sorted(dataset.nodes, key=lambda item: item.node_id):
        element = ET.SubElement(graph, _tag("node"), {"id": node.node_id})
        values = [
            ("n_protocol", node.protocol),
            ("n_latitude", node.latitude),
            ("n_longitude", node.longitude),
            ("n_confidence", node.confidence),
            ("n_observed_at", node.observed_at),
        ]
        for key, value in values:
            if value is not None:
                data = ET.SubElement(element, _tag("data"), {"key": key})
                data.text = str(value)
    ordered_links = sorted(enumerate(dataset.links), key=lambda pair: (
        min(pair[1].source, pair[1].target), max(pair[1].source, pair[1].target),
        pair[1].observed_at, pair[0]
    ))
    for output_index, (_, link) in enumerate(ordered_links):
        element = ET.SubElement(graph, _tag("edge"), {
            "id": f"e{output_index}", "source": link.source, "target": link.target
        })
        for key, value in (("e_quality", link.quality), ("e_observed_at", link.observed_at)):
            if value is not None:
                data = ET.SubElement(element, _tag("data"), {"key": key})
                data.text = str(value)
    return ET.tostring(root, encoding="unicode", xml_declaration=True)
