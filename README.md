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

## Initial architecture

1. **Ingestion:** import supported MeshCore, Meshtastic, Reticulum, and field-survey data through documented adapters.
2. **Normalization:** retain original source fields while mapping common concepts into a versioned schema.
3. **Geospatial store:** nodes, observations, links, timestamps, uncertainty, and provenance.
4. **Analysis:** coverage summaries, connectivity views, gap detection, and resilience indicators.
5. **Presentation/export:** map layers, filters, reports, and machine-readable exports.

## Milestones

- [ ] Define node, observation, link, and coverage data models.
- [ ] Establish source adapters and a sample anonymized dataset.
- [ ] Build a map prototype with timestamp and confidence indicators.
- [ ] Add coverage-gap and isolated-node analysis.
- [ ] Add time-series comparison and export formats.
- [ ] Validate predictions against field measurements.

## Data quality

Every observation should carry its source, collection time, location accuracy where available, and confidence. Predicted coverage must be distinguishable from measured reception. Do not publish precise private node locations without authorization.

## Integration

ATLAS can consume topology and health information from NOTORYX GATEWAY and operational status from NOTORYX Ops, while remaining useful as an independent analysis tool.

## Current state

This repository is a newly created project foundation. No live coverage map, data ingestion, or RF prediction engine exists yet.
