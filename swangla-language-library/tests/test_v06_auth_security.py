"""Security and privacy tests for v0.6.0 persistent auth, scrypt, sessions, and RBAC."""

from __future__ import annotations

from pathlib import Path

import pytest

from swangla.auth import (
    AccessDeniedError,
    AuthenticationError,
    Authenticator,
    InvalidRoleError,
    PasswordPolicyError,
    UserRegistry,
    authorize_token,
    hash_password,
    verify_password,
)


def test_password_hashing_and_policy() -> None:
    with pytest.raises(PasswordPolicyError):
        hash_password("short")
    h1 = hash_password("strong-pass-123")
    h2 = hash_password("strong-pass-123")
    assert h1 != h2  # unique random salt per hash
    assert "strong-pass-123" not in h1
    assert verify_password("strong-pass-123", h1) is True
    assert verify_password("wrong-pass-123", h1) is False
    assert verify_password("strong-pass-123", "not-a-valid-hash") is False


def test_auth_rbac_deactivation_expiration_and_audit(tmp_path: Path) -> None:
    with UserRegistry(tmp_path / "auth.db") as reg:
        with pytest.raises(InvalidRoleError):
            reg.create_user(user_id="bad", username="bad", password="strong-password", role="superuser")

        reg.create_user(user_id="u-adm", username="admin1", password="admin-password", role="admin")
        reg.create_user(user_id="u-rev", username="rev1", password="rev-password", role="reviewer")
        reg.create_user(user_id="u-con", username="con1", password="con-password", role="community_contributor")

        # Plaintext password never persisted in DB
        raw_db = (tmp_path / "auth.db").read_bytes()
        assert b"admin-password" not in raw_db
        assert b"rev-password" not in raw_db

        auth = Authenticator(reg)
        with pytest.raises(AuthenticationError):
            auth.login("admin1", "wrong-password")

        # Expired session rejected
        expired = auth.login("admin1", "admin-password", ttl_seconds=-1)
        with pytest.raises(AuthenticationError):
            auth.authenticate_token(expired["token"])

        # Valid RBAC checks
        con_sess = auth.login("con1", "con-password")
        assert authorize_token(auth, con_sess["token"], "submission.create")["user_id"] == "u-con"
        with pytest.raises(AccessDeniedError):
            authorize_token(auth, con_sess["token"], "review.community_verify")
        with pytest.raises(AccessDeniedError):
            authorize_token(auth, con_sess["token"], "promotion.execute")

        rev_sess = auth.login("rev1", "rev-password")
        assert authorize_token(auth, rev_sess["token"], "review.community_verify")["user_id"] == "u-rev"
        with pytest.raises(AccessDeniedError):
            authorize_token(auth, rev_sess["token"], "promotion.execute")

        # Deactivation revokes active tokens immediately
        reg.set_active("u-rev", False, actor_id="u-adm")
        with pytest.raises(AuthenticationError):
            auth.authenticate_token(rev_sess["token"])
        with pytest.raises(AuthenticationError):
            auth.login("rev1", "rev-password")

        # Audit log records actions
        actions = [ev["action"] for ev in reg.audit_log()]
        assert "user.created" in actions
        assert "auth.login_failed" in actions
        assert "user.deactivated" in actions
