"""Tests for v0.6.0 REST Portal API, auth enforcement, privacy, and HTML portal UI."""

from __future__ import annotations

from pathlib import Path

from swangla.api import Dictionary, PortalApp
from swangla.auth import UserRegistry


def test_backward_compatible_dictionary_import() -> None:
    assert len(Dictionary()) == 147


def test_portal_api_endpoints_auth_privacy_and_html(tmp_path: Path) -> None:
    auth_db = tmp_path / "auth.db"
    fw_db = tmp_path / "fw.db"
    rq_db = tmp_path / "rq.db"

    with UserRegistry(auth_db) as reg:
        reg.create_user(user_id="u-rev", username="rev1", password="strong-rev-password", role="reviewer", display_name="Private Reviewer")
        reg.create_user(user_id="u-con", username="con1", password="strong-con-password", role="community_contributor", display_name="Private Speaker")

    app = PortalApp(auth_db_path=auth_db, fieldwork_db_path=fw_db, review_db_path=rq_db)

    # HTML portal contains all 10 required sections
    code, ctype, html = app.handle_request("GET", "/")
    assert code == 200 and "text/html" in ctype
    for label in (
        "Dashboard",
        "Dictionary Explorer",
        "Vocabulary Submission",
        "Sentence Collection",
        "Review Management",
        "Village Research",
        "Dialect Comparison",
        "Audio Collection",
        "Cultural Archive",
        "Data-Quality Reports",
    ):
        assert label in html

    # Public dictionary search + pagination + entry detail + 404
    code, _, data = app.handle_request("GET", "/api/dictionary?q=water&page=1&page_size=1")
    assert code == 200 and data["total"] == 2 and len(data["items"]) == 1
    assert app.handle_request("GET", "/api/dictionary/lae-lsi-m-0001")[0] == 200
    assert app.handle_request("GET", "/api/dictionary/NONEXISTENT")[0] == 404

    # Protected endpoints reject anonymous calls (401)
    assert app.handle_request("POST", "/api/submissions/word", body={"original_spelling": "X"})[0] == 401
    assert app.handle_request("GET", "/api/reviews/pending")[0] == 401
    assert app.handle_request("GET", "/api/reports/quality")[0] == 401

    # Login as contributor -> can submit consented word (redacted), CANNOT review (403)
    code, _, con_login = app.handle_request("POST", "/api/auth/login", body={"username": "con1", "password": "strong-con-password"})
    assert code == 200
    con_hdr = {"Authorization": f"Bearer {con_login['token']}"}

    # Missing consent -> 400
    assert app.handle_request("POST", "/api/submissions/word", headers=con_hdr, body={"original_spelling": "X", "variety_scope": "swangla_specific", "consent_granted": False})[0] == 400

    # Malicious SQL-like string handled safely as parameterized data
    code, _, created = app.handle_request(
        "POST",
        "/api/submissions/word",
        headers=con_hdr,
        body={"original_spelling": "Safe'; DROP TABLE entries;--", "variety_scope": "swangla_specific", "consent_granted": True, "public_attribution_allowed": False},
    )
    assert code == 201
    item_id = created["item_id"]

    assert app.handle_request("POST", "/api/submissions/sentence", headers=con_hdr, body={"native_text": "Demo sentence", "variety_scope": "swangla_specific", "consent_granted": True})[0] == 201
    assert app.handle_request("GET", "/api/reviews/pending", headers=con_hdr)[0] == 403
    assert app.handle_request("POST", f"/api/reviews/{item_id}", headers=con_hdr, body={"action": "approve"})[0] == 403

    # Login as reviewer -> sees redacted contributor & approves
    code, _, rev_login = app.handle_request("POST", "/api/auth/login", body={"username": "rev1", "password": "strong-rev-password"})
    rev_hdr = {"Authorization": f"Bearer {rev_login['token']}"}
    code, _, pend = app.handle_request("GET", "/api/reviews/pending", headers=rev_hdr)
    assert code == 200 and pend["total"] == 2
    assert "Private Speaker" not in str(pend)

    code, _, appr = app.handle_request("POST", f"/api/reviews/{item_id}", headers=rev_hdr, body={"action": "approve", "target_status": "community_verified"})
    assert code == 200 and appr["status"] == "community_verified"

    # Public stats, dialects, audio, archive, and authenticated quality report
    assert app.handle_request("GET", "/api/villages/stats")[0] == 200
    assert app.handle_request("GET", "/api/dialects/compare")[0] == 200
    assert app.handle_request("GET", "/api/audio")[0] == 200
    assert app.handle_request("GET", "/api/archive")[0] == 200
    code, _, qr = app.handle_request("GET", "/api/reports/quality", headers=rev_hdr)
    assert code == 200 and qr["historical_material"]["total_historical_entries"] == 147

    # Logout revokes token
    assert app.handle_request("POST", "/api/auth/logout", headers=rev_hdr)[0] == 200
    assert app.handle_request("GET", "/api/reviews/pending", headers=rev_hdr)[0] == 401
