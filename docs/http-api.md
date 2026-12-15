# HTTP API

The API stores and analyzes dataset snapshots on your own computer. It uses only the Python standard library.

```bash
python -m notoryx_atlas.server --database atlas.db --port 8765
```

A new random token is printed at each start. To keep one token, set `NOTORYX_ATLAS_TOKEN` (at least 32 characters) before starting; it is then not printed. Every request except `GET /health` needs it:

```bash
curl -H "Authorization: Bearer $TOKEN" \
  --data-binary @export.json \
  "http://127.0.0.1:8765/api/v1/snapshots?protocol=meshcore&source_name=survey"
```

## Endpoints

| Method and path | Result |
| --- | --- |
| `GET /health` | `{"status": "ok"}`, no token needed |
| `GET /api/v1/snapshots` | Manifests, newest first. Optional `protocol`, `limit` (1 to 500, default 100), `offset` |
| `POST /api/v1/snapshots` | Saves the JSON body. Needs `protocol` (`meshcore` or `meshtastic`) and `source_name` |
| `GET /api/v1/snapshots/{id}` | One manifest |
| `DELETE /api/v1/snapshots/{id}` | Permanently deletes a snapshot |
| `GET /api/v1/snapshots/{id}/dataset` | Normalized dataset. Optional `precision` |
| `GET /api/v1/snapshots/{id}/geojson` | GeoJSON. Optional `precision` |
| `GET /api/v1/snapshots/{id}/topology` | Components, isolated and critical nodes, bridge links, density |
| `GET /api/v1/snapshots/{id}/issues` | Integrity findings |
| `GET /api/v1/compare?before={id}&after={id}` | Changes between two snapshots |

Errors are JSON: `{"error": "message"}`. Uploads use the interchange format described in the README and can be up to 32 MiB. Unknown or repeated query parameters are refused.

## Security and privacy

- The server listens on `127.0.0.1` only. The connection is not encrypted, so do not forward the port to a network.
- **Locations are exact unless you pass `precision`** (0 to 6 decimal places). Two decimals is roughly 1 km.
- Responses are marked `no-store`, cannot be framed or read by other websites, and do not name the Python version.
- Unexpected errors return a generic message. Details go to the server's terminal output.

`create_app(store, token)` in `notoryx_atlas.api` returns a standard WSGI application. `notoryx_atlas.security` holds the token check and the response headers as separate middleware.
