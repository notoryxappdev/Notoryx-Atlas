# NOTORYX ATLAS

**Status:** Project foundation / research  
**Role:** Mesh coverage intelligence, network mapping, and infrastructure visibility.

## Mission

Turn field observations and network telemetry into a useful picture of where a mesh works, where it is weak, and where additional infrastructure could improve coverage and resilience.

## Current Python foundation

The package provides immutable records for nodes, links, and observations; validates core field constraints; and analyzes connected components, isolated nodes, and structural articulation points.

### Import adapters

ATLAS exposes two JSON import entry points:

- `import_meshtastic(payload)`
- `import_meshcore(payload)`

Both accept a JSON string, UTF-8 bytes, or a Python mapping and return an `ImportedDataset` containing normalized tuples of nodes, links, and observations. The initial interchange envelope uses top-level `nodes`, `links`, and `observations` arrays (or ID-keyed objects for nodes), plus an optional root `observed_at` / `timestamp` / `generated_at`. The adapters recognize common field aliases such as `nodeId`, `nodeNum`, `publicKey`, `lat`, `lon`, `from`, `to`, and nested Meshtastic-style `position` objects.

These are normalization adapters for the documented ATLAS interchange envelope, not claims of complete compatibility with every native MeshCore or Meshtastic export version. No radio connection, network polling, or vendor API calls are performed. Preserve original source exports and verify field mappings before production ingestion.

Example:

```python
from notoryx_atlas.adapters import import_meshtastic

dataset = import_meshtastic({
    "observed_at": "2026-12-05T12:00:00Z",
    "nodes": [{"id": "node-1", "lat": 41.2, "lon": -73.1}],
    "links": [],
    "observations": [],
})
```

Datasets can be saved as snapshots in a local SQLite file; see [SQLite storage](docs/sqlite-storage.md). A token-protected [HTTP API](docs/http-api.md) serves them on your own computer.

## Design goals

- Map nodes, repeaters, gateways, and observed links with source and timestamp provenance.
- Distinguish confirmed measurements from inferred or predicted coverage.
- Show coverage gaps, isolated areas, weak links, and possible relay opportunities.
- Use time-aware views so stale observations are not mistaken for current conditions.
- Provide privacy controls for location precision, retention, and sharing.
- Export data in documented, interoperable formats.

## Planned architecture

1. **Ingestion:** validate and normalize supported MeshCore, Meshtastic, Reticulum, and field-survey data.
2. **Normalization:** retain original source fields while mapping common concepts into a versioned schema.
3. **Geospatial store:** nodes, observations, links, timestamps, uncertainty, and provenance.
4. **Analysis:** coverage summaries, connectivity views, gap detection, and resilience indicators.
5. **Presentation/export:** map layers, filters, reports, and machine-readable exports.

## Milestones

- [x] Define initial node, observation, and link data models.
- [x] Add initial connectivity and isolated-node analysis.
- [x] Add structural single-point-of-failure detection.
- [x] Add initial MeshCore and Meshtastic JSON interchange adapters.
- [ ] Validate mappings against representative native application exports.
- [ ] Build a map prototype with timestamp and confidence indicators.
- [ ] Add coverage-gap analysis and RF-aware prediction.
- [ ] Add time-series comparison and export formats.
- [ ] Validate predictions against field measurements.

## Data quality and privacy

Every observation should carry its source, collection time, location accuracy where available, and confidence. Predicted coverage must be distinguishable from measured reception. Do not publish precise private node locations without authorization.

## Integration

ATLAS can consume topology and health information from NOTORYX GATEWAY and operational status from NOTORYX Ops, while remaining useful as an independent analysis tool.

## Current limitations

No live coverage map, direct radio integration, or RF prediction engine exists yet. Topology analysis is limited to supplied links, and import adapters currently support the documented ATLAS interchange envelope rather than every upstream export format.
