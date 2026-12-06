# Normalized CSV import

ATLAS can reconstruct an `ImportedDataset` from the three normalized CSV sections produced by its CSV exporter. Use `dataset_from_csv(nodes, links, observations, protocol="unknown")`.

The import validates required headers, numeric values, booleans, and the existing domain-model constraints. Empty optional numeric fields become `None`. This is an interchange format, not a parser for arbitrary vendor CSV files; preserve source exports and map vendor-specific columns explicitly before import.
