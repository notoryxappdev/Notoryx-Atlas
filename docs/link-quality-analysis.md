# Link-quality summaries

link_quality_by_node(nodes, links) reports count, arithmetic mean, minimum, and maximum of non-null quality values on supplied links incident to each known node.

Each valid link contributes once to each distinct endpoint. Missing quality, self-links, and links with unknown endpoints are excluded. Duplicate records are counted as supplied.

The function does not normalize vendor-specific scales or imply calibrated signal strength, packet-delivery probability, or RF coverage.
