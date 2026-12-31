"""Regression tests for full-library audit fixes (v0.7.0)."""

from __future__ import annotations

import http.client
import json
import socket
import threading
import urllib.error
import urllib.request
from pathlib import Path

from swangla.api import PortalApp, create_server
from swangla.api.security import SlidingWindowRateLimiter
from swangla.auth import UserRegistry, bootstrap_admin
from swangla.cli import main
from swangla.dictionary import DictionaryStore, SQLiteDictionaryStore, audit_dictionary, load_sources_registry
from swangla.research import VillageDialectResearch, generate_quality_report


def test_fts5_special_characters_and_operators_do_not_crash() -> None:
    with SQLiteDictionaryStore() as db:
        for query in [
            "ghar-rang",
            "tot'",
            "tot\u2019",
            "a?b",
            "a:b",
            "()",
            "a + b",
            "OR",
            "AND",
            "NOT",
            "NEAR",
            "a*b",
        ]:
            hits = db.search(query)
            assert isinstance(hits, list)
        assert db.search("()") == []
        assert db.search("water")


def test_community_fieldwork_source_registered_and_redistributable() -> None:
    reg = load_sources_registry()
    assert "community-fieldwork" in reg
    assert reg["community-fieldwork"]["redistributable"] is True


def test_readonly_reports_do_not_create_stray_dbs(tmp_path: Path) -> None:
    fw_db = tmp_path / "missing_fw.db"
    rq_db = tmp_path / "missing_rq.db"
    vdr = VillageDialectResearch(fieldwork_db_path=str(fw_db))
    assert vdr.village_stats()["total_field_vocab"] == 0
    assert vdr.dialect_stats()["fieldwork_vocab_by_dialect"] == {}
    qr = generate_quality_report(fieldwork_db_path=str(fw_db), review_db_path=str(rq_db))
    assert qr["community_fieldwork_material"]["total_new_submissions"] == 0
    assert not fw_db.exists()
    assert not rq_db.exists()


def test_multiple_submissions_review_sync_and_promotion(tmp_path: Path) -> None:
    auth_db = tmp_path / "auth.db"
    fw_db = tmp_path / "fw.db"
    rq_db = tmp_path / "rq.db"
    dict_db = tmp_path / "swangla.db"
    promo_db = tmp_path / "promo.db"
    corpus_dir = tmp_path / "corpus"

    with SQLiteDictionaryStore(dict_db) as db:
        db.sync_from_json()
    with UserRegistry(auth_db) as reg:
        bootstrap_admin(reg, username="adm", password="strong-admin-password")

    app = PortalApp(
        auth_db_path=auth_db,
        fieldwork_db_path=fw_db,
        review_db_path=rq_db,
        dictionary_db_path=dict_db,
        promotion_db_path=promo_db,
        corpus_dir=corpus_dir,
    )
    code, _, login, extra = app.handle_request_with_headers(
        "POST",
        "/api/auth/login",
        body={"username": "adm", "password": "strong-admin-password", "use_cookie": True},
    )
    assert code == 200
    hdrs = {
        "Cookie": f"swangla_session={login['token']}",
        "X-CSRF-Token": login["csrf_token"],
    }

    # Two consecutive word submissions must get distinct IDs
    c1, _, w1 = app.handle_request(
        "POST",
        "/api/submissions/word",
        headers=hdrs,
        body={"original_spelling": "AlphaTerm", "variety_scope": "swangla_specific", "consent_granted": True},
    )
    c2, _, w2 = app.handle_request(
        "POST",
        "/api/submissions/word",
        headers=hdrs,
        body={"original_spelling": "BetaTerm", "variety_scope": "swangla_specific", "consent_granted": True},
    )
    assert c1 == 201 and c2 == 201
    assert w1["item_id"] != w2["item_id"]

    # Two consecutive sentence submissions must get distinct IDs
    s1_c, _, s1 = app.handle_request(
        "POST",
        "/api/submissions/sentence",
        headers=hdrs,
        body={"native_text": "Sentence one", "variety_scope": "swangla_specific", "consent_granted": True},
    )
    s2_c, _, s2 = app.handle_request(
        "POST",
        "/api/submissions/sentence",
        headers=hdrs,
        body={"native_text": "Sentence two", "variety_scope": "swangla_specific", "consent_granted": True},
    )
    assert s1_c == 201 and s2_c == 201
    assert s1["item_id"] != s2["item_id"]

    # Approving syncs status back into fieldwork.db -> /mine and /stats/summary reflect it
    assert (
        app.handle_request(
            "POST",
            f"/api/reviews/{w1['item_id']}",
            headers=hdrs,
            body={"action": "approve", "target_status": "community_verified"},
        )[0]
        == 200
    )
    mine = app.handle_request("GET", "/api/submissions/mine", headers=hdrs)[2]
    w1_mine = [v for v in mine["vocabulary"] if v["submission_id"] == w1["item_id"]][0]
    assert w1_mine["verification_status"] == "community_verified"
    assert app.handle_request("GET", "/api/stats/summary")[2]["community_verified_entries"] == 1

    # Promote word and verify promoted record passes source audit
    assert (
        app.handle_request(
            "POST",
            "/api/promotions/execute",
            headers=hdrs,
            body={"item_id": w1["item_id"]},
        )[0]
        == 200
    )
    # Approve & promote sentence into isolated corpus_dir
    assert (
        app.handle_request(
            "POST",
            f"/api/reviews/{s1['item_id']}",
            headers=hdrs,
            body={"action": "approve", "target_status": "community_verified"},
        )[0]
        == 200
    )
    assert (
        app.handle_request(
            "POST",
            "/api/promotions/execute",
            headers=hdrs,
            body={"item_id": s1["item_id"]},
        )[0]
        == 200
    )
    assert (corpus_dir / "modern_sentences.json").exists()

    # Logout expires cookie
    lo_code, _, _, lo_extra = app.handle_request_with_headers(
        "POST", "/api/auth/logout", headers=hdrs
    )
    assert lo_code == 200
    assert "Max-Age=0" in lo_extra.get("Set-Cookie", "")

    # Verify promoted record carries registered source_id and historical dict passes full audit
    with SQLiteDictionaryStore(dict_db) as db:
        promoted_hits = db.search("AlphaTerm")
        assert len(promoted_hits) == 1
        assert promoted_hits[0].source_id == "community-fieldwork"
        assert promoted_hits[0].source_id in load_sources_registry()
    assert audit_dictionary(DictionaryStore().load()).ok


def test_cli_multiple_fieldwork_submissions_and_review_sync(capsys, tmp_path: Path) -> None:
    fw_db = str(tmp_path / "fw.db")
    rq_db = str(tmp_path / "rq.db")
    assert main(["--fieldwork-db", fw_db, "--review-db", rq_db, "fieldwork-add-word", "WordOne", "--variety", "swangla_specific", "--consent"]) == 0
    id1 = json.loads(capsys.readouterr().out)["item_id"]
    assert main(["--fieldwork-db", fw_db, "--review-db", rq_db, "fieldwork-add-word", "WordTwo", "--variety", "swangla_specific", "--consent"]) == 0
    id2 = json.loads(capsys.readouterr().out)["item_id"]
    assert id1 != id2
    assert main([
        "--fieldwork-db", fw_db, "--review-db", rq_db,
        "fieldwork-review", id1, "--action", "approve", "--reviewer", "elder-1",
        "--role", "community_elder", "--target-status", "community_verified", "--comment", "ok",
    ]) == 0
    capsys.readouterr()
    assert main(["--fieldwork-db", fw_db, "--review-db", rq_db, "quality-report"]) == 0
    qr = json.loads(capsys.readouterr().out)
    assert qr["verification_summary"]["community_verified_entries"] == 1


def test_live_http_server_smoke_and_error_handling(tmp_path: Path) -> None:
    auth_db = tmp_path / "auth.db"
    fw_db = tmp_path / "fw.db"
    rq_db = tmp_path / "rq.db"
    with UserRegistry(auth_db) as reg:
        bootstrap_admin(reg, username="adm", password="strong-admin-password")
    app = PortalApp(
        auth_db_path=auth_db,
        fieldwork_db_path=fw_db,
        review_db_path=rq_db,
        security_config={
            "allowed_origins": set(),
            "cookie_secure": False,
            "tls_enabled": False,
            "max_request_bytes": 512,
        },
    )
    server = create_server("127.0.0.1", 0, app=app)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health") as resp:
            assert resp.status == 200
            assert resp.headers["X-Content-Type-Options"] == "nosniff"
            assert resp.headers["Cache-Control"] == "no-store"
            assert json.loads(resp.read().decode("utf-8"))["version"] == "0.7.0"

        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        try:
            # OPTIONS 204 clean response
            conn.request("OPTIONS", "/api/health")
            opt_resp = conn.getresponse()
            opt_resp.read()
            assert opt_resp.status == 204

            # Malformed Content-Length -> 400
            conn.request("POST", "/api/auth/login", body=b"{}", headers={"Content-Length": "abc"})
            bad_len = conn.getresponse()
            bad_len.read()
            assert bad_len.status == 400

            # Malformed JSON -> 400
            conn.request("POST", "/api/auth/login", body=b"{not-json", headers={"Content-Type": "application/json"})
            bad_json = conn.getresponse()
            bad_json.read()
            assert bad_json.status == 400

            # Oversized payload -> 413 with valid JSON body and Connection: close
            big_body = b'{"x":"' + (b"a" * 1024) + b'"}'
            conn.request("POST", "/api/auth/login", body=big_body, headers={"Content-Type": "application/json"})
            too_big = conn.getresponse()
            too_big_json = json.loads(too_big.read().decode("utf-8"))
            assert too_big.status == 413
            assert too_big.getheader("Connection") == "close"
            assert too_big_json["code"] == "payload_too_large"
        finally:
            conn.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_http_oversized_and_malformed_request_bodies(tmp_path: Path) -> None:
    auth_db = tmp_path / "auth.db"
    fw_db = tmp_path / "fw.db"
    rq_db = tmp_path / "rq.db"
    app = PortalApp(
        auth_db_path=auth_db,
        fieldwork_db_path=fw_db,
        review_db_path=rq_db,
        rate_limiter=SlidingWindowRateLimiter(max_requests=500, window_seconds=60),
        security_config={
            "allowed_origins": set(),
            "cookie_secure": False,
            "tls_enabled": False,
            "max_request_bytes": 512,
        },
    )
    server = create_server("127.0.0.1", 0, app=app)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        # Oversized bodies across sizes that previously triggered WinError 10053
        for size in (513, 1024, 8192, 65536, 262144, 1048576):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            try:
                conn.request(
                    "POST",
                    "/api/auth/login",
                    body=b"a" * size,
                    headers={"Content-Type": "application/json"},
                )
                resp = conn.getresponse()
                payload = json.loads(resp.read().decode("utf-8"))
                assert resp.status == 413, f"size={size} returned {resp.status}"
                assert resp.getheader("Content-Type") == "application/json"
                assert resp.getheader("Connection") == "close"
                assert payload["code"] == "payload_too_large"
            finally:
                conn.close()

        # Repeated reused-connection cycle (previously failed intermittently on Windows)
        for _ in range(15):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            try:
                conn.request("OPTIONS", "/api/health")
                r = conn.getresponse()
                r.read()
                assert r.status == 204

                conn.request("POST", "/api/auth/login", body=b"{}", headers={"Content-Length": "abc"})
                r = conn.getresponse()
                r.read()
                assert r.status == 400

                conn.request("POST", "/api/auth/login", body=b"bad", headers={"Content-Type": "application/json"})
                r = conn.getresponse()
                r.read()
                assert r.status == 400

                conn.request("POST", "/api/auth/login", body=b"a" * 2048, headers={"Content-Type": "application/json"})
                r = conn.getresponse()
                assert r.status == 413
                assert json.loads(r.read().decode("utf-8"))["code"] == "payload_too_large"
            finally:
                conn.close()

        # Malformed / negative / empty / signed / duplicate Content-Length & Transfer-Encoding
        bad_raw_requests = [
            b"POST /api/auth/login HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: -5\r\n\r\n",
            b"POST /api/auth/login HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: \r\n\r\n",
            b"POST /api/auth/login HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: +10\r\n\r\n",
            b"POST /api/auth/login HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 1_000\r\n\r\n",
            b"POST /api/auth/login HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 2\r\nContent-Length: 2\r\n\r\n{}",
            b"POST /api/auth/login HTTP/1.1\r\nHost: 127.0.0.1\r\nTransfer-Encoding: chunked\r\n\r\n0\r\n\r\n",
            b"POST /api/auth/login HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 100\r\n\r\nshort",
        ]
        for raw_req in bad_raw_requests:
            with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
                sock.sendall(raw_req)
                sock.shutdown(socket.SHUT_WR)
                data = b""
                while True:
                    chunk = sock.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                assert data.startswith(b"HTTP/1.0 400 "), f"unexpected response for {raw_req!r}: {data[:80]!r}"

        # Excessively large declared Content-Length (10 GiB) returns 413 safely without OOM/hang
        with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
            sock.sendall(
                b"POST /api/auth/login HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 10737418240\r\n\r\n"
            )
            sock.shutdown(socket.SHUT_WR)
            data = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                data += chunk
            assert data.startswith(b"HTTP/1.0 413 "), f"unexpected response: {data[:80]!r}"
            assert b"payload_too_large" in data

        # Missing Content-Length on POST with empty body still works cleanly (e.g. logout)
        with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
            sock.sendall(b"POST /api/auth/logout HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
            sock.shutdown(socket.SHUT_WR)
            data = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                data += chunk
            assert data.startswith(b"HTTP/1.0 200 "), f"unexpected response: {data[:80]!r}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
