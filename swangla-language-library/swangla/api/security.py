"""Production security controls: rate limiting, login lockout, CSRF, headers, CORS."""

from __future__ import annotations

import hmac
import os
import secrets
import threading
import time
from collections import defaultdict, deque
from typing import Any

MAX_REQUEST_BYTES = 1_048_576  # 1 MiB strict default


class SlidingWindowRateLimiter:
    """Thread-safe in-memory sliding-window rate limiter."""

    def __init__(self, max_requests: int = 120, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str) -> tuple[bool, int]:
        """Return ``(allowed, retry_after_seconds)``."""
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= self.max_requests:
                retry = max(1, int(self.window_seconds - (now - q[0])))
                return False, retry
            q.append(now)
            return True, 0


class LoginAttemptGuard:
    """Locks out repeated failed login attempts per username/client key."""

    def __init__(self, max_failures: int = 5, lockout_seconds: int = 300) -> None:
        self.max_failures = max_failures
        self.lockout_seconds = lockout_seconds
        self._failures: dict[str, list[float]] = defaultdict(list)
        self._locked_until: dict[str, float] = {}
        self._lock = threading.Lock()

    def check_locked(self, key: str) -> tuple[bool, int]:
        now = time.monotonic()
        with self._lock:
            until = self._locked_until.get(key, 0.0)
            if now < until:
                return True, max(1, int(until - now))
            if until and now >= until:
                self._locked_until.pop(key, None)
                self._failures.pop(key, None)
            return False, 0

    def record_failure(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.lockout_seconds
        with self._lock:
            recent = [t for t in self._failures[key] if t > cutoff]
            recent.append(now)
            self._failures[key] = recent
            if len(recent) >= self.max_failures:
                self._locked_until[key] = now + self.lockout_seconds

    def reset(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)
            self._locked_until.pop(key, None)


def generate_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def verify_csrf_token(supplied: str | None, expected: str | None) -> bool:
    if not supplied or not expected:
        return False
    return hmac.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8"))


def parse_cookies(headers: dict[str, str] | None) -> dict[str, str]:
    cookies: dict[str, str] = {}
    if not headers:
        return cookies
    for k, v in headers.items():
        if k.casefold() == "cookie":
            for part in v.split(";"):
                if "=" in part:
                    ck, cv = part.split("=", 1)
                    cookies[ck.strip()] = cv.strip()
    return cookies


def build_security_headers(
    *,
    is_api: bool = False,
    tls_enabled: bool = False,
    origin: str | None = None,
    allowed_origins: set[str] | None = None,
) -> dict[str, str]:
    """Build hardened HTTP response headers (no wildcard CORS with credentials)."""
    headers: dict[str, str] = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "no-referrer",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
        "Content-Security-Policy": (
            "default-src 'self'; script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'self'"
        ),
    }
    if is_api:
        headers["Cache-Control"] = "no-store"
    if tls_enabled:
        headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    if origin and allowed_origins and origin in allowed_origins:
        headers["Access-Control-Allow-Origin"] = origin
        headers["Access-Control-Allow-Credentials"] = "true"
        headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-CSRF-Token"
        headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        headers["Vary"] = "Origin"
    return headers


def load_security_config() -> dict[str, Any]:
    """Read security settings from environment variables (never hardcoded secrets)."""
    raw_origins = os.environ.get("SWANGLA_CORS_ORIGINS", "")
    origins = {o.strip() for o in raw_origins.split(",") if o.strip() and o.strip() != "*"}
    return {
        "allowed_origins": origins,
        "cookie_secure": os.environ.get("SWANGLA_COOKIE_SECURE", "0") == "1",
        "tls_enabled": os.environ.get("SWANGLA_TLS_ENABLED", "0") == "1",
        "max_request_bytes": int(os.environ.get("SWANGLA_MAX_REQUEST_BYTES", str(MAX_REQUEST_BYTES))),
    }
