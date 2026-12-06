# GeoJSON export

`dataset_to_geojson_dict(dataset)` and `dataset_to_geojson(dataset)` export normalized ATLAS records as a GeoJSON FeatureCollection.

- Nodes with coordinates become Point features using GeoJSON longitude/latitude order.
- Links become LineString features only when both endpoint nodes have coordinates.
- Nodes without coordinates and links that cannot be placed are omitted from the spatial output; they remain in the original dataset.
- Feature properties retain protocol, confidence, location accuracy, quality, and observation timestamps where applicable.

This export is a spatial view, not a lossless backup. Keep the original ATLAS JSON export when non-spatial records or complete interchange data must be preserved. Coordinates should be shared only when the source data is authorized for disclosure.
