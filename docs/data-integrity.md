# Dataset integrity diagnostics

Call `validate_dataset(dataset)` to receive a list of immutable `IntegrityIssue` records. The initial checks report:

- Duplicate node identifiers.
- Links with endpoints not present in the node collection.
- Self-links.
- Observations referencing unknown nodes.

The function does not mutate, discard, or repair imported data. Callers decide whether a finding is a warning or a blocking ingestion error. Findings are returned in deterministic order to support repeatable reports and tests.
