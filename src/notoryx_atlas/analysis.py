from .models import Link, Node, Observation

def isolated_nodes(nodes: list[Node], links: list[Link]) -> set[str]:
    connected = {endpoint for link in links for endpoint in (link.source, link.target)}
    return {node.node_id for node in nodes if node.node_id not in connected}

def coverage_ratio(observations: list[Observation]) -> float:
    measured = [item for item in observations if item.kind == "measured"]
    return sum(item.received for item in measured) / len(measured) if measured else 0.0
