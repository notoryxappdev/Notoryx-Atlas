# Dataset merge

`merge_datasets(datasets, duplicate_policy="error")` combines normalized datasets in input order. Nodes are keyed by `node_id`; identical link and observation records are deduplicated by their immutable values.

Conflicting node records fail by default. Choose `first` or `last` only when that precedence is intentional. Different protocol labels produce a merged dataset labeled `mixed`. The operation does not reconcile timestamps, infer missing values, or decide which source is more trustworthy.
