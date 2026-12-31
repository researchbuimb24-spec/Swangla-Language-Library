"""Hardened ThreadingHTTPServer runner with security headers, CORS, and body limits."""

from __future__ import annotations

import json
import re
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .app import PortalApp
from .security import build_security_headers

_DIGITS_RE = re.compile(r"^[0-9]+$")
_DRAIN_CHUNK_BYTES = 8192
_MAX_DRAIN_BYTES = 4 * 1024 * 1024  # 4 MiB cap prevents DoS while avoiding Windows TCP RST
_BAD_LENGTH_DRAIN_BYTES = 64 * 1024
_DRAIN_SOCKET_TIMEOUT = 0.25
_DRAIN_TIME_BUDGET = 1.5


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    app: PortalApp | None = None,
) -> ThreadingHTTPServer:
    portal = app or PortalApp()
    cfg = portal.security_config
    max_bytes = int(cfg["max_request_bytes"])

    class Handler(BaseHTTPRequestHandler):
        def _send(
            self,
            code: int,
            ctype: str,
            payload: Any,
            extra: dict[str, str] | None = None,
            *,
            close_connection: bool = False,
        ) -> None:
            raw = b"" if code == 204 else (
                payload.encode("utf-8") if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False).encode("utf-8")
            )
            self.send_response(code)
            if code != 204:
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
                if k.casefold() == "connection" and v.casefold() == "close":
                    close_connection = True
            if close_connection:
                if not any(k.casefold() == "connection" for k in (extra or {})):
                    self.send_header("Connection", "close")
                self.close_connection = True
            self.end_headers()
            if raw:
                self.wfile.write(raw)
            self.wfile.flush()

        def _finish_unconsumed_request(self, max_drain: int) -> None:
            """Flush a clean FIN and drain bounded unread bytes so Winsock won't RST."""
            self.close_connection = True
            try:
                self.connection.shutdown(socket.SHUT_WR)
            except OSError:
                pass
            if max_drain <= 0:
                return
            try:
                prev_timeout = self.connection.gettimeout()
                self.connection.settimeout(_DRAIN_SOCKET_TIMEOUT)
            except OSError:
                return
            drained = 0
            deadline = time.monotonic() + _DRAIN_TIME_BUDGET
            try:
                while drained < max_drain and time.monotonic() < deadline:
                    to_read = min(_DRAIN_CHUNK_BYTES, max_drain - drained)
                    chunk = self.rfile.read1(to_read) if hasattr(self.rfile, "read1") else self.rfile.read(to_read)
                    if not chunk:
                        break
                    drained += len(chunk)
            except (OSError, TimeoutError, ValueError):
                pass
            finally:
                try:
                    self.connection.settimeout(prev_timeout)
                except OSError:
                    pass

        def _read_json(self) -> tuple[str, dict[str, Any], int]:
            te = self.headers.get("Transfer-Encoding")
            if te and te.strip():
                return "unsupported_te", {}, _BAD_LENGTH_DRAIN_BYTES

            all_lengths = self.headers.get_all("Content-Length")
            if not all_lengths:
                return "ok", {}, 0
            if len(all_lengths) > 1:
                return "bad_length", {}, _BAD_LENGTH_DRAIN_BYTES

            raw_len = all_lengths[0].strip()
            if not _DIGITS_RE.fullmatch(raw_len):
                return "bad_length", {}, _BAD_LENGTH_DRAIN_BYTES

            length = int(raw_len)
            if length > max_bytes:
                return "too_large", {}, length
            if length == 0:
                return "ok", {}, 0

            raw = self.rfile.read(length)
            if len(raw) != length:
                return "incomplete_body", {}, 0
            try:
                data = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return "bad_json", {}, 0
            if not isinstance(data, dict):
                return "bad_json", {}, 0
            return "ok", data, 0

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
            status, body, length_hint = self._read_json()
            if status == "too_large":
                self._send(
                    413,
                    "application/json",
                    {"error": "Request body exceeds maximum allowed size.", "code": "payload_too_large"},
                    close_connection=True,
                )
                self._finish_unconsumed_request(min(length_hint, _MAX_DRAIN_BYTES))
                return
            if status == "unsupported_te":
                self._send(
                    400,
                    "application/json",
                    {"error": "Transfer-Encoding is not supported; supply Content-Length.", "code": "bad_request"},
                    close_connection=True,
                )
                self._finish_unconsumed_request(_BAD_LENGTH_DRAIN_BYTES)
                return
            if status == "bad_length":
                self._send(
                    400,
                    "application/json",
                    {"error": "Invalid Content-Length header.", "code": "bad_request"},
                    close_connection=True,
                )
                self._finish_unconsumed_request(_BAD_LENGTH_DRAIN_BYTES)
                return
            if status == "incomplete_body":
                self._send(
                    400,
                    "application/json",
                    {"error": "Incomplete request body.", "code": "bad_request"},
                    close_connection=True,
                )
                return
            if status == "bad_json":
                self._send(
                    400,
                    "application/json",
                    {"error": "Request body must be valid JSON object.", "code": "bad_request"},
                )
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
