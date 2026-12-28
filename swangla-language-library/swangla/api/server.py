"""Hardened ThreadingHTTPServer runner with security headers, CORS, and body limits."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .app import PortalApp
from .security import build_security_headers


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    app: PortalApp | None = None,
) -> ThreadingHTTPServer:
    portal = app or PortalApp()
    cfg = portal.security_config
    max_bytes = int(cfg["max_request_bytes"])

    class Handler(BaseHTTPRequestHandler):
        def _send(self, code: int, ctype: str, payload: Any, extra: dict[str, str] | None = None) -> None:
            raw = payload.encode("utf-8") if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(raw)))
            sec = build_security_headers(
                is_api=self.path.startswith("/api/"),
                tls_enabled=bool(cfg["tls_enabled"]),
                origin=self.headers.get("Origin"),
                allowed_origins=cfg["allowed_origins"],
            )
            for k, v in sec.items():
                self.send_header(k, v)
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> tuple[bool, dict[str, Any]]:
            length = int(self.headers.get("Content-Length") or "0")
            if length > max_bytes:
                return False, {}
            if length <= 0:
                return True, {}
            try:
                data = json.loads(self.rfile.read(length).decode("utf-8"))
                return True, (data if isinstance(data, dict) else {})
            except Exception:
                return True, {}

        def _client_ip(self) -> str:
            return str(self.client_address[0]) if self.client_address else "unknown"

        def do_OPTIONS(self) -> None:  # noqa: N802
            code, ctype, payload, extra = portal.handle_request_with_headers(
                "OPTIONS", self.path, headers=dict(self.headers), client_ip=self._client_ip()
            )
            self._send(code, ctype, payload, extra)

        def do_GET(self) -> None:  # noqa: N802
            code, ctype, payload, extra = portal.handle_request_with_headers(
                "GET", self.path, headers=dict(self.headers), client_ip=self._client_ip()
            )
            self._send(code, ctype, payload, extra)

        def do_POST(self) -> None:  # noqa: N802
            ok_size, body = self._read_json()
            if not ok_size:
                self._send(413, "application/json", {"error": "Request body exceeds maximum allowed size.", "code": "payload_too_large"})
                return
            code, ctype, payload, extra = portal.handle_request_with_headers(
                "POST", self.path, headers=dict(self.headers), body=body, client_ip=self._client_ip()
            )
            self._send(code, ctype, payload, extra)

        def log_message(self, format: str, *args: Any) -> None:  # pragma: no cover
            return

    return ThreadingHTTPServer((host, port), Handler)


def run_server(host: str = "127.0.0.1", port: int = 8000, app: PortalApp | None = None) -> None:  # pragma: no cover
    server = create_server(host=host, port=port, app=app)
    print(f"Swangla Research Portal listening on http://{host}:{port} (local/proxy use only)")
    try:
        server.serve_forever()
    finally:
        server.server_close()
