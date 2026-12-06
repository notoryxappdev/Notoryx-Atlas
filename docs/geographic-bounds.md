# Geographic bounding-box filtering

nodes_in_bounds(nodes, south, west, north, east) returns nodes whose known
WGS84 coordinates fall within an inclusive rectangle. Nodes without coordinates
are skipped and input order is preserved. Set west greater than east to select
a rectangle crossing the antimeridian.

This is coordinate filtering only. It does not calculate distance, terrain,
radio propagation, or actual communication reachability.
