# Spatial coverage grid

`aggregate_measured_coverage(nodes, observations, cell_size=0.01)` groups measured reception observations by fixed-degree latitude/longitude cells. Each result reports unique located nodes, measured observation count, received count, and success ratio. Inferred and predicted observations are excluded.

Cell dimensions are expressed in degrees, so their physical width varies with latitude. This utility performs geographic binning only; it does not predict radio propagation, account for terrain, or imply that a cell is uniformly covered.
