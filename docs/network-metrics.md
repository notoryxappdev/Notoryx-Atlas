# Network structure metrics

`degree_by_node(nodes, links)` returns the number of unique, known neighbors for every supplied node, including nodes with degree zero. Duplicate and reversed copies of the same edge do not inflate degree.

`network_summary(nodes, links)` returns node and unique-edge counts, connected-component count, isolated node IDs, articulation-point IDs, and simple undirected graph density.

These metrics describe the topology represented by supplied links. They do not estimate radio range, terrain effects, packet delivery, or real-world RF coverage. Unknown-endpoint links and self-links are ignored for these structural calculations; use `validate_dataset` separately to report data-integrity issues.
