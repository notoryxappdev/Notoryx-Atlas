# Location precision and privacy

Use redact_node_locations(nodes, precision=2) before sharing a dataset when
exact coordinates are not required. The function returns new immutable Node
records and rounds latitude and longitude to 0 through 6 decimal places.
Nodes without coordinates are unchanged.

Rounding is a disclosure-reduction measure, not anonymization or a privacy
guarantee. Physical uncertainty varies by latitude. Do not publish sensitive
locations without consent. The original dataset remains unchanged. The existing
location-accuracy field is preserved rather than recalculated, so consumers
should interpret it alongside rounded coordinates.
