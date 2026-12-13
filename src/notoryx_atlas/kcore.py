"""K-core decomposition for undirected topology."""
from .models import Link, Node

def node_core_numbers(nodes: list[Node], links: list[Link]) -> dict[str, int]:
    """Return each known node's core number using deterministic peeling.

    A node's core number is the largest k for which it belongs to the k-core.
    Unknown endpoints, self-links, and duplicate edges are ignored.
    """
    known={n.node_id for n in nodes}; adj={x:set() for x in known}
    for e in links:
        if e.source in known and e.target in known and e.source!=e.target:
            adj[e.source].add(e.target); adj[e.target].add(e.source)
    degree={x:len(v) for x,v in adj.items()}; remaining=set(known); core={}; k=0
    while remaining:
        eligible=sorted(x for x in remaining if degree[x]<=k)
        if not eligible:
            k+=1; continue
        for x in eligible:
            if x not in remaining: continue
            remaining.remove(x); core[x]=k
            for neighbor in adj[x] & remaining: degree[neighbor]-=1
    return dict(sorted(core.items()))

def k_core_nodes(nodes: list[Node], links: list[Link], k: int) -> set[str]:
    """Return node IDs in the induced k-core; k must be a non-negative integer."""
    if isinstance(k,bool) or not isinstance(k,int) or k<0: raise ValueError("k must be a non-negative integer")
    return {node_id for node_id, number in node_core_numbers(nodes,links).items() if number>=k}
