# ATLAS interchange format v1

The initial MeshCore and Meshtastic adapters accept a portable JSON envelope. The accompanying JSON Schema is at [atlas-v1.schema.json](../schemas/atlas-v1.schema.json).

## Envelope

- Set `schema_version` to `"1.0"` when using the versioned format.
- Provide a root `observed_at`, `timestamp`, or `generated_at`, or a timestamp on every record.
- Provide `nodes` (or `contacts`), `links` (or `edges`), and `observations` (or `telemetry`).
- Nodes may be arrays or objects keyed by node identifier. Links and observations are arrays.
- Node coordinates are optional but latitude and longitude must be supplied together and within geographic bounds.
- Link quality and confidence values are in the inclusive range 0–1.
- Observation `kind` is `measured`, `inferred`, or `predicted`; omitted kind defaults to `measured` in the Python adapter.

## Example

```json
{
  "schema_version": "1.0",
  "observed_at": "2026-12-05T12:00:00Z",
  "nodes": [{"id": "relay-01", "latitude": 41.2, "longitude": -73.1}],
  "links": [{"source": "relay-01", "target": "relay-02", "quality": 0.82}],
  "observations": [{"node_id": "relay-01", "received": true, "source": "field-log", "kind": "measured"}]
}
```

## Compatibility and validation

The schema describes the documented interchange envelope, not every native upstream export. Adapter validation remains authoritative for required identifiers, timestamps, coordinate pairing, and domain model invariants. The schema intentionally permits unknown properties so source metadata can be preserved. Keep original exports and validate representative data before production ingestion.
