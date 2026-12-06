# NOTORYX ATLAS

**Status:** Project foundation / research  
**Role:** Mesh coverage intelligence, network mapping, and infrastructure visibility.

## Mission

Turn field observations and network telemetry into a useful picture of where a mesh works, where it is weak, and where additional infrastructure could improve coverage and resilience.

## Design goals

- Map nodes, repeaters, gateways, and observed links with source and timestamp provenance.
- Distinguish confirmed measurements from inferred or predicted coverage.
- Show coverage gaps, isolated areas, weak links, and possible relay opportunities.
- Use time-aware views so stale observations are not mistaken for current conditions.
- Provide privacy controls for location precision, retention, and sharing.
- Export data in documented, interoperable formats.

## Current Python foundation

The initial Python package provides immutable domain records for nodes, links, and observations. Model constructors reject invalid confidence/quality values, incomplete coordinate pairs, out-of-range coordinates, negative location accuracy, and missing identifiers.

Topology utilities currently provide:

- connected_components(nodes, links): partitions the observed undirected graph.
- critical_nodes(nodes, links): identifies articulation points whose removal would split a connected component.
- isolated_nodes(nodes, links): finds declared nodes with no observed link.
- coverage_ratio(observations): calculates the reception ratio using measured observations only.

The critical-node result is a structural indicator based on supplied links. It is not an RF propagation prediction and does not establish that a node is physically reachable. Inputs should be time-filtered before analysis when current-state reporting is required.

## Planned architecture

1. **Ingestion:** import supported MeshCore, Meshtastic, Reticulum, and field-survey data through documented adapters.
2. **Normalization:** retain original source fields while mapping common concepts into a versioned schema.
3. **Geospatial store:** nodes, observations, links, timestamps, uncertainty, and provenance.
4. **Analysis:** coverage summaries, connectivity views, gap detection, and resilience indicators.
5. **Presentation/export:** map layers, filters, reports, and machine-readable exports.

## Milestones

- [x] Define initial node, observation, and link data models.
- [x] Add initial connectivity and isolated-node analysis.
- [x] Add structural single-point-of-failure detection.
- [ ] Establish source adapters and a sample anonymized dataset.
- [ ] Build a map prototype with timestamp and confidence indicators.
- [ ] Add coverage-gap analysis and RF-aware prediction.
- [ ] Add time-series comparison and export formats.
- [ ] Validate predictions against field measurements.

## Data quality and privacy

Every observation should carry its source, collection time, location accuracy where available, and confidence. Predicted coverage must be distinguishable from measured reception. Do not publish precise private node locations without authorization.

## Integration

ATLAS can consume topology and health information from NOTORYX GATEWAY and operational status from NOTORYX Ops, while remaining useful as an independent analysis tool.

## Current limitations

No live coverage map, source ingestion adapters, geospatial persistence layer, or RF prediction engine exists yet. The current graph analysis is intentionally limited to the links supplied by callers.
