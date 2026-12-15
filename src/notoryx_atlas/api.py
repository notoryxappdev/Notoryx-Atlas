"""Authenticated JSON API over stored ATLAS snapshots, as a WSGI application."""
from __future__ import annotations

import json
import re
import traceback
from collections.abc import Callable, Iterable
from dataclasses import asdict, replace
from datetime import datetime, timezone
from http import HTTPStatus
from typing import Any
from urllib.parse import parse_qsl

from .adapters import ImportedDataset, import_meshcore, import_meshtastic
from .bridges import bridge_links
from .diff import diff_datasets
from .geojson import dataset_to_geojson_dict
from .metrics import network_summary
from .privacy import redact_node_locations
from .security import WsgiApp, require_bearer_token, security_headers
from .serialization import dataset_to_dict
from .storage import SnapshotNotFoundError, SnapshotStore, StoredSnapshot
from .validation import validate_dataset

DEFAULT_MAX_BODY_BYTES = 32 * 1024 * 1024
MAX_PAGE_SIZE = 500

_IMPORTERS = {"meshcore": import_meshcore, "meshtastic": import_meshtastic}
_ID = re.compile(r"[0-9]{1,18}")


class _HttpError(Exception):
    def __init__(self, status: HTTPStatus, message: str, headers: Iterable[tuple[str, str]] = ()) -> None:
        super().__init__(message)
        self.status = status
        self.headers = tuple(headers)


class _Request:
    def __init__(self, environ: dict[str, Any], max_body_bytes: int) -> None:
        self._environ = environ
        self._max_body_bytes = max_body_bytes
        self.method: str = environ["REQUEST_METHOD"]
        self.path: str = environ.get("PATH_INFO", "")

    def query(self, *allowed: str) -> dict[str, str]:
        """Return query values. Unknown or repeated names are errors, so a
        misspelled ``precision`` can never return exact locations."""
        result: dict[str, str] = {}
        try:
            pairs = parse_qsl(
                self._environ.get("QUERY_STRING", ""), keep_blank_values=True, errors="strict"
            )
        except ValueError as exc:
            raise _HttpError(HTTPStatus.BAD_REQUEST, "query string is not valid") from exc
        for name, value in pairs:
            if name not in allowed:
                raise _HttpError(HTTPStatus.BAD_REQUEST, f"unknown query parameter {name!r}")
            if name in result:
                raise _HttpError(HTTPStatus.BAD_REQUEST, f"query parameter {name!r} is repeated")
            result[name] = value
        return result

    def body(self) -> bytes:
        declared = self._environ.get("CONTENT_LENGTH") or ""
        if not declared:
            raise _HttpError(HTTPStatus.LENGTH_REQUIRED, "Content-Length is required")
        if not _ID.fullmatch(declared):
            raise _HttpError(HTTPStatus.BAD_REQUEST, "Content-Length is not valid")
        length = int(declared)
        if length > self._max_body_bytes:
            raise _HttpError(
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE, f"body is larger than {self._max_body_bytes} bytes"
            )
        try:
            data = self._environ["wsgi.input"].read(length)
        except OSError as exc:
            raise _HttpError(HTTPStatus.BAD_REQUEST, "body could not be read") from exc
        if len(data) != length:
            raise _HttpError(HTTPStatus.BAD_REQUEST, "body is shorter than Content-Length")
        return data


def _integer(query: dict[str, str], name: str, default: int | None, low: int, high: int) -> int | None:
    value = query.get(name)
    if value is None:
        return default
    if not _ID.fullmatch(value) or not low <= int(value) <= high:
        raise _HttpError(HTTPStatus.BAD_REQUEST, f"{name} must be an integer between {low} and {high}")
    return int(value)


def _snapshot_dict(stored: StoredSnapshot) -> dict[str, Any]:
    return {"id": stored.snapshot_id, **asdict(stored.manifest)}


_Response = tuple[HTTPStatus, Any, list[tuple[str, str]]]


class _Api:
    def __init__(self, store: SnapshotStore, max_body_bytes: int) -> None:
        self._store = store
        self._max_body_bytes = max_body_bytes
        self._routes: tuple[tuple[str, re.Pattern[str], Callable[..., _Response]], ...] = tuple(
            (method, re.compile(pattern), handler)
            for method, pattern, handler in (
                ("GET", r"/health", self._health),
                ("GET", r"/api/v1/snapshots", self._list),
                ("POST", r"/api/v1/snapshots", self._create),
                ("GET", r"/api/v1/snapshots/([0-9]{1,18})", self._get),
                ("DELETE", r"/api/v1/snapshots/([0-9]{1,18})", self._delete),
                ("GET", r"/api/v1/snapshots/([0-9]{1,18})/dataset", self._dataset),
                ("GET", r"/api/v1/snapshots/([0-9]{1,18})/geojson", self._geojson),
                ("GET", r"/api/v1/snapshots/([0-9]{1,18})/topology", self._topology),
                ("GET", r"/api/v1/snapshots/([0-9]{1,18})/issues", self._issues),
                ("GET", r"/api/v1/compare", self._compare),
            )
        )

    def __call__(self, environ: dict[str, Any], start_response: Callable[..., Any]) -> Iterable[bytes]:
        try:
            status, content, headers = self._dispatch(_Request(environ, self._max_body_bytes))
            body = b"" if content is None else json.dumps(content, allow_nan=False).encode()
        except _HttpError as exc:
            status, headers = exc.status, list(exc.headers)
            body = json.dumps({"error": str(exc)}).encode()
        except SnapshotNotFoundError as exc:
            status, headers = HTTPStatus.NOT_FOUND, []
            body = json.dumps({"error": str(exc)}).encode()
        except Exception:
            # Details go to the server log only: they can contain file paths.
            traceback.print_exc(file=environ["wsgi.errors"])
            status, headers = HTTPStatus.INTERNAL_SERVER_ERROR, []
            body = b'{"error": "internal error"}'
        if status is not HTTPStatus.NO_CONTENT:
            headers = [
                ("Content-Type", "application/json; charset=utf-8"),
                ("Content-Length", str(len(body))),
                *headers,
            ]
        start_response(f"{status.value} {status.phrase}", headers)
        return [body] if body else []

    def _dispatch(self, request: _Request) -> _Response:
        methods = []
        for method, pattern, handler in self._routes:
            match = pattern.fullmatch(request.path)
            if match is None:
                continue
            if method == request.method:
                return handler(request, *(int(value) for value in match.groups()))
            methods.append(method)
        if methods:
            raise _HttpError(
                HTTPStatus.METHOD_NOT_ALLOWED, "method not allowed", [("Allow", ", ".join(methods))]
            )
        raise _HttpError(HTTPStatus.NOT_FOUND, "no such endpoint")

    def _health(self, request: _Request) -> _Response:
        request.query()
        return HTTPStatus.OK, {"status": "ok"}, []

    def _list(self, request: _Request) -> _Response:
        query = request.query("protocol", "limit", "offset")
        snapshots = self._store.list(
            protocol=query.get("protocol"),
            limit=_integer(query, "limit", 100, 1, MAX_PAGE_SIZE),
            offset=_integer(query, "offset", 0, 0, 10**12),
        )
        return HTTPStatus.OK, {"snapshots": [_snapshot_dict(item) for item in snapshots]}, []

    def _create(self, request: _Request) -> _Response:
        query = request.query("protocol", "source_name")
        importer = _IMPORTERS.get(query.get("protocol", ""))
        if importer is None:
            raise _HttpError(HTTPStatus.BAD_REQUEST, "protocol must be meshcore or meshtastic")
        source_name = query.get("source_name", "").strip()
        if not 1 <= len(source_name) <= 200:
            raise _HttpError(HTTPStatus.BAD_REQUEST, "source_name must have 1 to 200 characters")
        body = request.body()
        try:
            dataset = importer(body)
            # Text with unpaired surrogates is valid JSON but cannot be stored.
            json.dumps(dataset_to_dict(dataset), ensure_ascii=False).encode()
        except RecursionError as exc:
            raise _HttpError(HTTPStatus.UNPROCESSABLE_ENTITY, "JSON is nested too deeply") from exc
        except (TypeError, ValueError) as exc:
            raise _HttpError(HTTPStatus.UNPROCESSABLE_ENTITY, f"dataset is not valid: {exc}") from exc
        stored = self._store.save(
            dataset, source_name=source_name, imported_at=datetime.now(timezone.utc)
        )
        return (
            HTTPStatus.CREATED,
            {"snapshot": _snapshot_dict(stored), "issue_count": len(validate_dataset(dataset))},
            [("Location", f"/api/v1/snapshots/{stored.snapshot_id}")],
        )

    def _get(self, request: _Request, snapshot_id: int) -> _Response:
        request.query()
        return HTTPStatus.OK, {"snapshot": _snapshot_dict(self._store.get(snapshot_id))}, []

    def _delete(self, request: _Request, snapshot_id: int) -> _Response:
        request.query()
        self._store.delete(snapshot_id)
        return HTTPStatus.NO_CONTENT, None, []

    def _load_located(self, request: _Request, snapshot_id: int) -> ImportedDataset:
        precision = _integer(request.query("precision"), "precision", None, 0, 6)
        dataset = self._store.load(snapshot_id)
        if precision is None:
            return dataset
        return replace(dataset, nodes=tuple(redact_node_locations(dataset.nodes, precision)))

    def _dataset(self, request: _Request, snapshot_id: int) -> _Response:
        return HTTPStatus.OK, dataset_to_dict(self._load_located(request, snapshot_id)), []

    def _geojson(self, request: _Request, snapshot_id: int) -> _Response:
        return HTTPStatus.OK, dataset_to_geojson_dict(self._load_located(request, snapshot_id)), []

    def _topology(self, request: _Request, snapshot_id: int) -> _Response:
        request.query()
        dataset = self._store.load(snapshot_id)
        nodes, links = list(dataset.nodes), list(dataset.links)
        return (
            HTTPStatus.OK,
            {**asdict(network_summary(nodes, links)), "bridge_links": bridge_links(nodes, links)},
            [],
        )

    def _issues(self, request: _Request, snapshot_id: int) -> _Response:
        request.query()
        issues = validate_dataset(self._store.load(snapshot_id))
        return HTTPStatus.OK, {"issues": [asdict(item) for item in issues]}, []

    def _compare(self, request: _Request) -> _Response:
        query = request.query("before", "after")
        before, after = (_integer(query, name, None, 1, 10**18) for name in ("before", "after"))
        if before is None or after is None:
            raise _HttpError(HTTPStatus.BAD_REQUEST, "before and after are required")
        old, new = self._store.load(before), self._store.load(after)
        try:
            difference = diff_datasets(old, new)
        except ValueError as exc:
            raise _HttpError(HTTPStatus.UNPROCESSABLE_ENTITY, str(exc)) from exc
        return HTTPStatus.OK, {"before": before, "after": after, **asdict(difference)}, []


def create_app(
    store: SnapshotStore, token: str, *, max_body_bytes: int = DEFAULT_MAX_BODY_BYTES
) -> WsgiApp:
    """Create the API. Everything except ``/health`` needs the bearer token."""
    return security_headers(
        require_bearer_token(_Api(store, max_body_bytes), token, public_paths={"/health"})
    )
