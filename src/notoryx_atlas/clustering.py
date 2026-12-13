"""Clustering coefficients for undirected mesh topology."""
from .models import Link, Node

def clustering_coefficients(nodes: list[Node], links: list[Link]) -> dict[str, float]:
    known = {n.node_id for n in nodes}
    adj = {n: set() for n in known}
    for e in links:
        if e.source in known and e.target in known and e.source != e.target:
            adj[e.source].add(e.target); adj[e.target].add(e.source)
    out = {}
    for n, neighbors_set in sorted(adj.items()):
        neighbors = sorted(neighbors_set); possible = len(neighbors) * (len(neighbors)-1) // 2
        connected = sum(1 for i, a in enumerate(neighbors) for b in neighbors[i+1:] if b in adj[a])
        out[n] = connected / possible if possible else 0.0
    return out

def average_clustering_coefficient(nodes: list[Node], links: list[Link]) -> float:
    values = list(clustering_coefficients(nodes, links).values())
    return sum(values) / len(values) if values else 0.0
