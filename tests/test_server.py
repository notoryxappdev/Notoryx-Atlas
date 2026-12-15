import http.client
import json
import threading
from contextlib import contextmanager

from notoryx_atlas import server as server_module
from notoryx_atlas.api import create_app
from notoryx_atlas.server import HOST, main, make_local_server
from notoryx_atlas.storage import SnapshotStore

TOKEN = "t" * 40


@contextmanager
def running(tmp_path):
    with make_local_server(create_app(SnapshotStore(tmp_path / "atlas.db"), TOKEN), 0) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


def request(server, method, path, body=None, token=TOKEN):
    connection = http.client.HTTPConnection(HOST, server.server_port, timeout=10)
    connection.request(method, path, body, {"Authorization": f"Bearer {token}"})
    response = connection.getresponse()
    result = response.status, response.read(), response.headers
    connection.close()
    return result


def test_real_requests(tmp_path):
    with running(tmp_path) as server:
        assert server.server_address[0] == "127.0.0.1"
        upload = "/api/v1/snapshots?protocol=meshcore&source_name=caf%C3%A9"
        status, body, headers = request(server, "POST", upload, b'{"nodes": []}')
        assert status == 201
        assert json.loads(body)["snapshot"]["source_name"] == "café"
        assert headers.get_all("Server") == ["NOTORYX-ATLAS"]
        location = headers["Location"]
        assert request(server, "GET", location)[0] == 200
        assert request(server, "GET", location, token="wrong")[0] == 401
        assert request(server, "DELETE", location)[:2] == (204, b"")


def test_idle_connection_does_not_block_others(tmp_path):
    with running(tmp_path) as server:
        idle = http.client.HTTPConnection(HOST, server.server_port)
        idle.connect()
        assert request(server, "GET", "/health")[0] == 200
        idle.close()


def test_main_reports_startup_problems(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv(server_module.TOKEN_VARIABLE, "short")
    assert main(["--database", str(tmp_path / "a.db"), "--port", "0"]) == 1
    monkeypatch.setenv(server_module.TOKEN_VARIABLE, TOKEN)
    assert main(["--database", str(tmp_path / "missing" / "a.db")]) == 1
    assert main(["--database", str(tmp_path / "a.db"), "--port", "99999"]) == 1
    output = capsys.readouterr()
    assert output.err.count("Cannot start ATLAS") == 3
    assert TOKEN not in output.err + output.out
