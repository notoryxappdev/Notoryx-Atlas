# Observation history

`coverage_history(observations, interval_seconds)` groups measured observations into UTC epoch-aligned buckets. Each `CoverageBucket` reports its UTC start timestamp, measured count, received count, and measured success ratio.

- Inferred and predicted observations are excluded.
- Timestamps with offsets are normalized to UTC; timestamps without offsets are treated as UTC.
- Empty intervals are omitted rather than synthesized.
- A positive integer interval is required.

This provides a deterministic aggregation primitive for timeline charts and period comparisons. It does not infer unobserved time periods or claim that historical measurements represent current coverage.
