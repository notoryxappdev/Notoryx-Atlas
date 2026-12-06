# Topology pathfinding

`shortest_path(nodes, links, source, target)` uses breadth-first search to return a minimum-hop path through the supplied undirected topology. It returns a list of node IDs, or `None` when either endpoint is unknown or no path exists.

Neighbor traversal is sorted so equal-length routes resolve deterministically. Unknown-endpoint links and self-links are ignored. Link quality, directionality, radio reachability, airtime, and live route state are not modeled; a returned path is a structural candidate only.
