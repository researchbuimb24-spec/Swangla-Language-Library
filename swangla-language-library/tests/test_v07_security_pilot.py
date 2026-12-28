"""v0.7.0 tests: rate limit, login lockout, CSRF, cookies, headers, onboarding, pilot routes."""

from __future__ import annotations

from pathlib import Path

import pytest

from swangla.api import PortalApp
from swangla.api.security import (
    LoginAttemptGuard,
    SlidingWindowRateLimiter,
    build_security_headers,
)
from swangla.auth import AuthError, AuthenticationError, Authenticator, UserRegistry, bootstrap_admin, reset_password
from swangla.dictionary import SQLiteDictionaryStore
from swangla.research import generate_quality_report


def test_rate_limiting_and_login_lockout(tmp_path: Path) -> None:
    auth_db = tmp_path / "auth.db"
    with UserRegistry(auth_db) as reg:
        bootstrap_admin(reg, username="adm", password="admin-strong-password")
        with pytest.raises(AuthError):
            bootstrap_admin(reg, username="adm2", password="another-password")

    rl = SlidingWindowRateLimiter(max_requests=3, window_seconds=60)
    lg = LoginAttemptGuard(max_failures=2, lockout_seconds=60)
    app = PortalApp(auth_db_path=auth_db, rate_limiter=rl, login_guard=lg)

    # First 2 wrong logins fail (401), 3rd is locked (429)
    assert app.handle_request("POST", "/api/auth/login", body={"username": "adm", "password": "wrong"})[0] == 401
    assert app.handle_request("POST", "/api/auth/login", body={"username": "adm", "password": "wrong"})[0] == 401
    code, _, _, extra = app.handle_request_with_headers(
        "POST", "/api/auth/login", body={"username": "adm", "password": "admin-strong-password"}
    )
    assert code == 429 and "Retry-After" in extra

    # Rate limit exceeded on 4th call
    assert app.handle_request("POST", "/api/auth/login", body={"username": "adm", "password": "wrong"})[0] == 429


def test_cookie_csrf_protection_and_security_headers(tmp_path: Path) -> None:
    auth_db = tmp_path / "auth.db"
    fw_db = tmp_path / "fw.db"
    rq_db = tmp_path / "rq.db"
    dict_db = tmp_path / "swangla.db"
    promo_db = tmp_path / "promo.db"

    with SQLiteDictionaryStore(dict_db) as db:
        db.sync_from_json()
    with UserRegistry(auth_db) as reg:
        bootstrap_admin(reg, username="adm", password="admin-strong-password")

    app = PortalApp(
        auth_db_path=auth_db,
        fieldwork_db_path=fw_db,
        review_db_path=rq_db,
        dictionary_db_path=dict_db,
        promotion_db_path=promo_db,
    )

    code, _, data, extra = app.handle_request_with_headers(
        "POST", "/api/auth/login", body={"username": "adm", "password": "admin-strong-password", "use_cookie": True}
    )
    assert code == 200
    assert "HttpOnly" in extra["Set-Cookie"]
    assert "SameSite=Strict" in extra["Set-Cookie"]
    cookie_hdr = {"Cookie": f"swangla_session={data['token']}"}

    # Cookie POST WITHOUT CSRF token -> 403
    assert app.handle_request("POST", "/api/submissions/word", headers=cookie_hdr, body={"original_spelling": "X", "variety_scope": "swangla_specific", "consent_granted": True})[0] == 403

    # Cookie POST WITH valid CSRF token -> 201
    csrf_hdr = {**cookie_hdr, "X-CSRF-Token": data["csrf_token"]}
    code, _, created = app.handle_request(
        "POST",
        "/api/submissions/word",
        headers=csrf_hdr,
        body={"original_spelling": "PilotUniqueTerm", "variety_scope": "swangla_specific", "consent_granted": True},
    )
    assert code == 201
    item_id = created["item_id"]

    # Audio metadata submission + my submissions + stats summary
    assert app.handle_request(
        "POST", "/api/submissions/audio", headers=csrf_hdr, body={"target_id": item_id, "format": "wav", "consent_granted": True}
    )[0] == 201
    assert len(app.handle_request("GET", "/api/submissions/mine", headers=cookie_hdr)[2]["vocabulary"]) == 1
    assert app.handle_request("GET", "/api/stats/summary")[2]["historical_entries"] == 147

    # Approve -> Preview -> Execute promotion
    assert app.handle_request("POST", f"/api/reviews/{item_id}", headers=csrf_hdr, body={"action": "approve", "target_status": "community_verified"})[0] == 200
    assert app.handle_request("POST", "/api/promotions/preview", headers=csrf_hdr, body={"item_id": item_id})[2]["eligible"] is True
    assert app.handle_request("POST", "/api/promotions/execute", headers=csrf_hdr, body={"item_id": item_id})[0] == 200

    # Security headers & CORS (no wildcard)
    hdrs = build_security_headers(is_api=True, tls_enabled=True, origin="https://example.org", allowed_origins={"https://example.org"})
    assert hdrs["X-Content-Type-Options"] == "nosniff"
    assert hdrs["X-Frame-Options"] == "DENY"
    assert hdrs["Cache-Control"] == "no-store"
    assert "Strict-Transport-Security" in hdrs
    assert hdrs["Access-Control-Allow-Origin"] == "https://example.org"


def test_password_reset_revokes_sessions_and_export_readiness(tmp_path: Path) -> None:
    auth_db = tmp_path / "auth.db"
    with UserRegistry(auth_db) as reg:
        reg.create_user(user_id="u-1", username="user1", password="old-strong-password", role="researcher")
        auth = Authenticator(reg)
        sess = auth.login("user1", "old-strong-password")
        reset_password(reg, user_id="u-1", new_password="new-strong-password", actor_id="admin-001")
        with pytest.raises(AuthenticationError):
            auth.authenticate_token(sess["token"])
        assert auth.login("user1", "new-strong-password")["user"]["user_id"] == "u-1"

    qr = generate_quality_report(fieldwork_db_path=str(tmp_path / "fw.db"), review_db_path=str(tmp_path / "rq.db"))
    assert qr["export_readiness"]["historical_export_ready"] is True
    assert qr["export_readiness"]["community_verified_export_ready"] is False
