from collections import defaultdict
from .models import Link, Node

def connected_components(nodes: list[Node], links: list[Link]) -> list[set[str]]:
    graph = defaultdict(set)
    for link in links:
        graph[link.source].add(link.target)
        graph[link.target].add(link.source)
    remaining = {node.node_id for node in nodes}
    components = []
    while remaining:
        root = next(iter(remaining))
        component = {root}
        stack = [root]
        while stack:
            current = stack.pop()
            for neighbor in graph[current]:
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    component.add(neighbor)
                    stack.append(neighbor)
        remaining -= component
        components.append(component)
    return components
