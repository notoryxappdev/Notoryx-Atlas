# CSV export

ATLAS provides nodes_to_csv(dataset), links_to_csv(dataset), and observations_to_csv(dataset). Each returns CSV text with a stable header. Node rows are sorted by node ID; link and observation rows preserve input order. Optional values are empty fields.

These exports contain normalized ATLAS fields only. They do not preserve arbitrary upstream fields or reproduce a complete native MeshCore or Meshtastic export.
