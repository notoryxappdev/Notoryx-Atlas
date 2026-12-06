# Geospatial utilities

ATLAS provides coordinate-based proximity helpers for nodes with known latitude and longitude:

- `haversine_distance_m(lat_a, lon_a, lat_b, lon_b)` returns great-circle surface distance in metres.
- `nodes_within_radius(nodes, latitude, longitude, radius_m)` returns located nodes and their distances, nearest first. Nodes without coordinates are skipped.

These are geometric proximity calculations only. They do not account for terrain, antenna height, frequency, transmit power, obstructions, Fresnel clearance, or receiver sensitivity. They must not be presented as RF coverage predictions.
