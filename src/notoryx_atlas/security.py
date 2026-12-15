"""WSGI middleware for bearer-token access and protective response headers."""
from __future__ import annotations

import hashlib
import hmac
from collections.abc import Callable, Collection, Iterable
from typing import Any

WsgiApp = Callable[[dict[str, Any], Callable[..., Any]], Iterable[bytes]]

MIN_TOKEN_LENGTH = 32

SECURITY_HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Permissions-Policy": "camera=(), geolocation=(), microphone=()",
    "Referrer-Policy": "no-referrer",
    "Server": "NOTORYX-ATLAS",  # otherwise the server announces its Python version
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
}


def security_headers(app: WsgiApp) -> WsgiApp:
    """Add protective headers to every response, errors included.

    A header the application already set is kept.
    """

    def wrapped(environ: dict[str, Any], start_response: Callable[..., Any]) -> Iterable[bytes]:
        def start(status: str, headers: list[tuple[str, str]], exc_info: Any = None) -> Any:
            present = {name.lower() for name, _ in headers}
            extra = [item for item in SECURITY_HEADERS.items() if item[0].lower() not in present]
            return start_response(status, [*headers, *extra], exc_info)

        return app(environ, start)

    return wrapped


def require_bearer_token(app: WsgiApp, token: str, *, public_paths: Collection[str] = ()) -> WsgiApp:
    """Refuse requests without ``Authorization: Bearer <token>``.

    Only exact matches in ``public_paths`` skip the check.
    """
    if not isinstance(token, str) or len(token) < MIN_TOKEN_LENGTH:
        raise ValueError(f"token must have at least {MIN_TOKEN_LENGTH} characters")
    if not token.isascii() or not token.isprintable() or " " in token:
        raise ValueError("token must contain only printable ASCII characters without spaces")
    expected = hashlib.sha256(token.encode("ascii")).digest()
    public = frozenset(public_paths)

    def wrapped(environ: dict[str, Any], start_response: Callable[..., Any]) -> Iterable[bytes]:
        if environ.get("PATH_INFO", "") not in public:
            scheme, _, supplied = environ.get("HTTP_AUTHORIZATION", "").partition(" ")
            digest = hashlib.sha256(supplied.strip().encode("utf-8", "surrogateescape")).digest()
            if scheme.lower() != "bearer" or not hmac.compare_digest(digest, expected):
                body = b'{"error": "a valid bearer token is required"}'
                start_response("401 Unauthorized", [
                    ("Content-Type", "application/json; charset=utf-8"),
                    ("Content-Length", str(len(body))),
                    ("WWW-Authenticate", 'Bearer realm="notoryx-atlas"'),
                ])
                return [body]
        return app(environ, start_response)

    return wrapped
