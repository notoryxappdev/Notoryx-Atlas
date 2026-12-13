"""KML export for located ATLAS nodes and links."""
from __future__ import annotations

from xml.etree import ElementTree as ET

from .adapters import ImportedDataset

_NS = "http://www.opengis.net/kml/2.2"
ET.register_namespace("", _NS)


def _tag(name: str) -> str:
    return f"{{{_NS}}}{name}"


def _extended_data(parent: ET.Element, values: list[tuple[str, object]]) -> None:
    container = ET.SubElement(parent, _tag("ExtendedData"))
    for name, value in values:
        if value is not None:
            item = ET.SubElement(container, _tag("Data"), {"name": name})
            ET.SubElement(item, _tag("value")).text = str(value)


def dataset_to_kml(dataset: ImportedDataset) -> str:
    """Export located nodes and links with located endpoints to KML 2.2.

    Unlocated nodes are omitted, as are links unless both endpoints have
    coordinates. Link endpoints must still reference known nodes. ATLAS
    observations are not represented by this geographic map export.
    """
    node_ids = [node.node_id for node in dataset.nodes]
    if len(node_ids) != len(set(node_ids)):
        raise ValueError("KML export requires unique node identifiers")
    by_id = {node.node_id: node for node in dataset.nodes}
    for link in dataset.links:
        if link.source not in by_id or link.target not in by_id:
            raise ValueError("KML export requires links to reference known nodes")

    root = ET.Element(_tag("kml"))
    document = ET.SubElement(root, _tag("Document"))
    ET.SubElement(document, _tag("name")).text = "ATLAS topology"

    for node in sorted(dataset.nodes, key=lambda item: item.node_id):
        if node.latitude is None or node.longitude is None:
            continue
        placemark = ET.SubElement(document, _tag("Placemark"))
        ET.SubElement(placemark, _tag("name")).text = node.node_id
        _extended_data(placemark, [
            ("protocol", node.protocol),
            ("confidence", node.confidence),
            ("observed_at", node.observed_at),
            ("location_accuracy_m", node.location_accuracy_m),
        ])
        point = ET.SubElement(placemark, _tag("Point"))
        ET.SubElement(point, _tag("coordinates")).text = f"{node.longitude},{node.latitude},0"

    ordered_links = sorted(dataset.links, key=lambda link: (
        min(link.source, link.target), max(link.source, link.target), link.observed_at
    ))
    for index, link in enumerate(ordered_links):
        source, target = by_id[link.source], by_id[link.target]
        if any(value is None for value in (
            source.latitude, source.longitude, target.latitude, target.longitude
        )):
            continue
        placemark = ET.SubElement(document, _tag("Placemark"))
        ET.SubElement(placemark, _tag("name")).text = f"{link.source} — {link.target}"
        _extended_data(placemark, [
            ("source", link.source),
            ("target", link.target),
            ("quality", link.quality),
            ("observed_at", link.observed_at),
        ])
        line = ET.SubElement(placemark, _tag("LineString"))
        ET.SubElement(line, _tag("tessellate")).text = "1"
        ET.SubElement(line, _tag("coordinates")).text = (
            f"{source.longitude},{source.latitude},0 "
            f"{target.longitude},{target.latitude},0"
        )

    return ET.tostring(root, encoding="unicode", xml_declaration=True)
