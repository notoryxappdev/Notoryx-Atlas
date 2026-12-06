# Bridge-link analysis

bridge_links(nodes, links) identifies supplied undirected links whose removal would increase the number of connected components. It complements articulation-point analysis by finding single-link dependencies.

Unknown endpoints and self-links are ignored. Parallel links are treated as distinct edges. Results are deterministic endpoint pairs.

This is structural graph analysis, not a prediction of radio reachability, link reliability, or real-world RF failure.
