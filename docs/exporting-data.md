# Exporting normalized datasets

Use `dataset_to_dict(dataset)` to obtain a JSON-compatible ATLAS v1 envelope, or `dataset_to_json(dataset)` to serialize it as deterministic JSON text.

The export preserves normalized node coordinates, location accuracy, confidence, link quality, observation provenance, timestamps, and measured/inferred/predicted kind. It also includes the source protocol and `schema_version: "1.0"`.

This is a normalized interchange export, not a byte-for-byte copy of the original upstream payload. Unknown source-specific fields that were not mapped into ATLAS models are not retained by this exporter.
