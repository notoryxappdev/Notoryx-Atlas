"""Run the ATLAS API on this computer: ``python -m notoryx_atlas.server``."""
from __future__ import annotations

import argparse
import os
import secrets
import sys
from collections.abc import Sequence
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

from .api import create_app
from .security import WsgiApp
from .storage import SnapshotStore, StorageError

HOST = "127.0.0.1"
TOKEN_VARIABLE = "NOTORYX_ATLAS_TOKEN"


class _Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class _Handler(WSGIRequestHandler):
    timeout = 30  # seconds without data before an idle connection is dropped

    def handle(self) -> None:
        try:
            super().handle()
        except TimeoutError:
            pass  # browsers open spare connections and never use them


def make_local_server(app: WsgiApp, port: int = 8765) -> WSGIServer:
    """Create a server that only this computer can reach. Port 0 picks a free port.

    Other interfaces are not offered because the connection is not encrypted.
    """
    return make_server(HOST, port, app, server_class=_Server, handler_class=_Handler)


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m notoryx_atlas.server", description=__doc__)
    parser.add_argument("--database", default="atlas.db", help="SQLite file, created if missing")
    parser.add_argument("--port", type=int, default=8765)
    options = parser.parse_args(arguments)

    supplied = os.environ.get(TOKEN_VARIABLE)
    token = supplied or secrets.token_urlsafe(32)
    try:
        app = create_app(SnapshotStore(options.database), token)
        server = make_local_server(app, options.port)
    except (OSError, OverflowError, StorageError, ValueError) as exc:
        print(f"Cannot start ATLAS: {exc}", file=sys.stderr)
        return 1
    with server:
        print(f"ATLAS API: http://{HOST}:{server.server_port}", flush=True)
        if not supplied:
            print(f"Token for this run: {token}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
