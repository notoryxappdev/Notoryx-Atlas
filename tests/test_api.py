import io
import json
import sqlite3
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from notoryx_atlas.adapters import import_meshtastic
from notoryx_atlas.api import create_app
from notoryx_atlas.security import SECURITY_HEADERS, require_bearer_token, security_headers
from notoryx_atlas.storage import SnapshotStore

FIXTURE = (Path(__file__).parent / "fixtures" / "synthetic_mesh_v1.json").read_bytes()
TOKEN = "test-token-" + "x" * 32
UPLOAD = "/api/v1/snapshots?protocol=meshtastic&source_name=survey"


class Client:
    def __init__(self, app):
        self.app = app
        self.log = io.StringIO()

    def __call__(self, method, url, body=None, *, authorization=f"Bearer {TOKEN}", **environ):
        parts = urlsplit(url)
        request = {
            "REQUEST_METHOD": method, "PATH_INFO": parts.path, "QUERY_STRING": parts.query,
            "wsgi.input": io.BytesIO(body or b""), "wsgi.errors": self.log,
        }
        if body is not None:
            request["CONTENT_LENGTH"] = str(len(body))
        if authorization is not None:
            request["HTTP_AUTHORIZATION"] = authorization
        request.update(environ)
        seen = {}

        def start_response(status, headers, exc_info=None):
            seen["status"], seen["headers"] = int(status.split()[0]), dict(headers)

        content = b"".join(self.app(request, start_response))
        return seen["status"], json.loads(content) if content else None, seen["headers"]


@pytest.fixture
def store(tmp_path):
    return SnapshotStore(tmp_path / "atlas.db")


@pytest.fixture
def client(store):
    return Client(create_app(store, TOKEN, max_body_bytes=100_000))


@pytest.fixture
def snapshot(client):
    return client("POST", UPLOAD, FIXTURE)[1]["snapshot"]["id"]


def test_upload_then_read_back(client, store):
    status, body, headers = client("POST", UPLOAD, FIXTURE)
    assert status == 201
    assert body["issue_count"] == 0
    assert body["snapshot"]["source_name"] == "survey"
    assert body["snapshot"]["node_count"] == 4
    assert client("GET", headers["Location"])[1] == {"snapshot": body["snapshot"]}
    assert store.load(body["snapshot"]["id"]) == import_meshtastic(FIXTURE)


def test_downloaded_dataset_can_be_uploaded_again(client, snapshot):
    exported = client("GET", f"/api/v1/snapshots/{snapshot}/dataset")[1]
    again = client("POST", UPLOAD, json.dumps(exported).encode())[1]["snapshot"]
    original = client("GET", f"/api/v1/snapshots/{snapshot}")[1]["snapshot"]
    assert again["fingerprint"] == original["fingerprint"]


def test_list_and_delete(client, snapshot):
    other = client("POST", UPLOAD.replace("meshtastic", "meshcore"), b'{"nodes": []}')[1]["snapshot"]["id"]
    ids = lambda url: [item["id"] for item in client("GET", url)[1]["snapshots"]]
    assert ids("/api/v1/snapshots") == [other, snapshot]
    assert ids("/api/v1/snapshots?limit=1&offset=1") == [snapshot]
    assert ids("/api/v1/snapshots?protocol=meshcore") == [other]
    assert client("DELETE", f"/api/v1/snapshots/{other}")[:2] == (204, None)
    assert client("DELETE", f"/api/v1/snapshots/{other}")[0] == 404
    assert ids("/api/v1/snapshots") == [snapshot]


def test_topology_and_issues(client, snapshot):
    topology = client("GET", f"/api/v1/snapshots/{snapshot}/topology")[1]
    assert topology["critical_node_ids"] == ["mesh-a2"]
    assert topology["component_count"] == 1
    assert topology["bridge_links"] == [["mesh-a1", "mesh-a2"], ["mesh-a2", "mesh-a3"], ["mesh-a2", "mesh-a4"]]
    broken = b'{"observed_at": "t", "nodes": [{"id": "a"}], "links": [{"from": "a", "to": "b"}]}'
    body = client("POST", UPLOAD, broken)[1]
    assert body["issue_count"] == 1
    issues = client("GET", f"/api/v1/snapshots/{body['snapshot']['id']}/issues")[1]["issues"]
    assert [item["code"] for item in issues] == ["unknown_link_endpoint"]


def test_precision_rounds_locations(client):
    data = b'{"observed_at": "t", "nodes": [{"id": "a", "lat": 1.23456, "lon": -2.34567}]}'
    base = f"/api/v1/snapshots/{client('POST', UPLOAD, data)[1]['snapshot']['id']}"
    assert client("GET", f"{base}/dataset")[1]["nodes"][0]["latitude"] == 1.23456
    assert client("GET", f"{base}/dataset?precision=1")[1]["nodes"][0]["latitude"] == 1.2
    feature = client("GET", f"{base}/geojson?precision=0")[1]["features"][0]
    assert feature["geometry"]["coordinates"] == [-2, 1]
    # A misspelling must fail instead of returning exact locations.
    for bad in ("precison=1", "precision=", "precision=7", "precision=1&precision=6", "precision=%EF%BC%91"):
        assert client("GET", f"{base}/dataset?{bad}")[0] == 400


def test_compare(client, snapshot):
    empty = client("POST", UPLOAD, b"{}")[1]["snapshot"]["id"]
    body = client("GET", f"/api/v1/compare?before={empty}&after={snapshot}")[1]
    assert body["added_node_ids"] == ["mesh-a1", "mesh-a2", "mesh-a3", "mesh-a4"]
    assert len(body["added_links"]) == 3
    assert client("GET", f"/api/v1/compare?before={empty}")[0] == 400
    assert client("GET", f"/api/v1/compare?before={empty}&after=999")[0] == 404
    twins = b'{"observed_at": "t", "nodes": [{"id": "a"}, {"id": "a"}]}'
    duplicate = client("POST", UPLOAD, twins)[1]["snapshot"]["id"]
    assert client("GET", f"/api/v1/compare?before={empty}&after={duplicate}")[0] == 422


@pytest.mark.parametrize("authorization", [
    None, "", "Bearer", "Bearer ", f"Basic {TOKEN}", TOKEN, f"Bearer {TOKEN}x", f"Bearer {TOKEN[:-1]}",
    "Bearer \udcffé",
])
@pytest.mark.parametrize("url", ["/api/v1/snapshots", "/nothing", "/health/", "//health"])
def test_everything_but_health_needs_the_token(client, authorization, url):
    status, body, headers = client("GET", url, authorization=authorization)
    assert status == 401
    assert headers["WWW-Authenticate"].startswith("Bearer")
    assert TOKEN not in json.dumps(body)


def test_unauthorized_requests_change_nothing(client, store, snapshot):
    assert client("POST", UPLOAD, FIXTURE, authorization=None)[0] == 401
    assert client("DELETE", f"/api/v1/snapshots/{snapshot}", authorization=None)[0] == 401
    assert [item.snapshot_id for item in store.list()] == [snapshot]


def test_health_is_public_and_bearer_is_case_insensitive(client):
    assert client("GET", "/health", authorization=None)[:2] == (200, {"status": "ok"})
    assert client("GET", "/api/v1/snapshots", authorization=f"bearer {TOKEN}")[0] == 200


@pytest.mark.parametrize("method, url, expected", [
    ("GET", "/", 404),
    ("GET", "/api/v1/snapshots/1x", 404),
    ("GET", "/api/v1/snapshots/١", 404),
    ("GET", "/api/v1/snapshots/99", 404),
    ("GET", "/api/v1/snapshots/99/dataset", 404),
    ("PUT", "/api/v1/snapshots", 405),
    ("GET", "/api/v1/snapshots?limit=0", 400),
    ("GET", "/api/v1/snapshots?limit=501", 400),
    ("GET", "/api/v1/snapshots?offset=-1", 400),
    ("GET", "/api/v1/snapshots?protocol=%ff", 400),
])
def test_request_errors(client, method, url, expected):
    status, body, headers = client(method, url)
    assert status == expected
    assert body["error"]
    if expected == 405:
        assert headers["Allow"] == "GET, POST"


@pytest.mark.parametrize("body", [
    b"", b"not json", b"[]", b"\xff", b'{"nodes": 5}', b'{"nodes": [{"id": "a"}]}',
    b'{"observed_at": "t", "nodes": [{"id": "a", "lat": 100, "lon": 0}]}',
    b'{"observed_at": "t", "nodes": [{"id": "a", "accuracy": 1e999}]}',
    b'{"observed_at": "t", "nodes": [{"id": "\\ud800"}]}',
    b'{"observed_at": "t", "observations": [{"id": "a", "received": true, "source": "s", "kind": []}]}',
    b"[" * 90_000,
])
def test_bad_uploads_are_refused_and_not_stored(client, store, body):
    assert client("POST", UPLOAD, body)[0] == 422
    assert store.list() == ()
    assert client.log.getvalue() == ""


@pytest.mark.parametrize("url", [
    "/api/v1/snapshots", "/api/v1/snapshots?protocol=other&source_name=x",
    "/api/v1/snapshots?protocol=meshcore", "/api/v1/snapshots?protocol=meshcore&source_name=%20",
    f"/api/v1/snapshots?protocol=meshcore&source_name={'x' * 201}",
])
def test_upload_needs_protocol_and_source(client, url):
    assert client("POST", url, b"{}")[0] == 400


def test_upload_size_rules(client):
    assert client("POST", UPLOAD)[0] == 411
    assert client("POST", UPLOAD, b" " * 100_001)[0] == 413
    assert client("POST", UPLOAD, b"{}", CONTENT_LENGTH="-1")[0] == 400
    assert client("POST", UPLOAD, b"{}", CONTENT_LENGTH="50")[0] == 400


def test_odd_text_survives(client):
    name = 'a\u0000b ‮<script> \U0001f4e1'
    data = json.dumps({"observed_at": "t", "nodes": [{"id": name}]}).encode()
    created = client("POST", UPLOAD, data)[1]["snapshot"]["id"]
    assert client("GET", f"/api/v1/snapshots/{created}/dataset")[1]["nodes"][0]["id"] == name


def test_internal_errors_hide_details(client, store, snapshot):
    connection = sqlite3.connect(store.path)
    connection.execute("UPDATE nodes SET confidence = 0.1")
    connection.commit()
    connection.close()
    status, body, _ = client("GET", f"/api/v1/snapshots/{snapshot}/dataset")
    assert (status, body) == (500, {"error": "internal error"})
    assert "fingerprint" in client.log.getvalue()


def test_every_response_has_security_headers(client, snapshot):
    responses = [
        client("GET", "/health"), client("GET", "/nothing"), client("GET", "/", authorization=None),
        client("POST", UPLOAD, b"x"), client("DELETE", f"/api/v1/snapshots/{snapshot}"),
    ]
    assert [item[0] for item in responses] == [200, 404, 401, 422, 204]
    for _, _, headers in responses:
        assert SECURITY_HEADERS.items() <= headers.items()
        assert not any(name.startswith("Access-Control") for name in headers)


def test_application_headers_take_priority():
    def page(environ, start_response):
        start_response("200 OK", [("content-security-policy", "default-src 'self'")])
        return [b"{}"]

    headers = Client(security_headers(page))("GET", "/")[2]
    assert headers["content-security-policy"] == "default-src 'self'"
    assert "Content-Security-Policy" not in headers


@pytest.mark.parametrize("token", ["", "short", "x" * 31, "x" * 40 + " ", "é" * 40, None])
def test_weak_tokens_are_refused(token):
    with pytest.raises(ValueError):
        require_bearer_token(lambda *_: [], token)
