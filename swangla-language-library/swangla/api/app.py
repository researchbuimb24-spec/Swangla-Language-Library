"""Hardened REST Research Portal API (rate limiting, lockout, CSRF, cookies, RBAC)."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from ..archive import CulturalArchive
from ..auth import (
    AccessDeniedError,
    AuthenticationError,
    Authenticator,
    UserRegistry,
    authorize_token,
)
from ..dictionary import DictionaryStore, search_entries
from ..fieldwork import FieldworkError, FieldworkSessionManager, SentenceCollector, VocabularyCollector
from ..fieldwork.fieldwork_session import default_fieldwork_db_path
from ..integration import PromotionError, SubmissionPromoter
from ..research import DialectComparator, VillageDialectResearch, generate_quality_report
from ..speech import ASR_MODEL_STATUS, AudioLinkManager, PRONUNCIATION_SCORING_STATUS
from ..verification import AuthorizationError, ReviewQueue, Reviewer, ReviewerRegistry, VerificationWorkflowError
from .portal import render_portal_html
from .security import (
    LoginAttemptGuard,
    SlidingWindowRateLimiter,
    generate_csrf_token,
    load_security_config,
    parse_cookies,
    verify_csrf_token,
)


def _header(headers: dict[str, str] | None, name: str) -> str | None:
    if not headers:
        return None
    target = name.casefold()
    for k, v in headers.items():
        if k.casefold() == target:
            return v
    return None


def _extract_auth(headers: dict[str, str] | None) -> tuple[str | None, bool]:
    """Return ``(token, from_cookie)`` supporting Bearer header or session cookie."""
    auth_hdr = _header(headers, "Authorization")
    if auth_hdr and auth_hdr.lower().startswith("bearer "):
        return auth_hdr[7:].strip(), False
    cookies = parse_cookies(headers)
    if "swangla_session" in cookies:
        return cookies["swangla_session"], True
    return None, False


def _paginate(items: list[Any], qs: dict[str, list[str]]) -> dict[str, Any]:
    try:
        page = max(1, int(qs.get("page", ["1"])[0]))
        page_size = min(100, max(1, int(qs.get("page_size", ["20"])[0])))
    except ValueError as exc:
        raise ValueError("Invalid pagination parameters 'page' / 'page_size'.") from exc
    start = (page - 1) * page_size
    return {
        "page": page,
        "page_size": page_size,
        "total": len(items),
        "items": items[start : start + page_size],
    }


class PortalApp:
    """Testable REST handler separating HTTP/security logic from linguistic core."""

    def __init__(
        self,
        *,
        dictionary_path: str | None = None,
        dictionary_db_path: Path | str | None = None,
        auth_db_path: Path | str | None = None,
        fieldwork_db_path: Path | str | None = None,
        review_db_path: Path | str | None = None,
        promotion_db_path: Path | str | None = None,
        audio_links: AudioLinkManager | None = None,
        archive_dir: Path | str | None = None,
        corpus_dir: Path | str | None = None,
        rate_limiter: SlidingWindowRateLimiter | None = None,
        login_guard: LoginAttemptGuard | None = None,
        security_config: dict[str, Any] | None = None,
    ) -> None:
        self.dictionary_path = dictionary_path
        self.dictionary_db_path = dictionary_db_path
        self.auth_db_path = auth_db_path
        self.fieldwork_db_path = fieldwork_db_path
        self.review_db_path = review_db_path
        self.promotion_db_path = promotion_db_path
        self.audio_links = audio_links or AudioLinkManager()
        self.archive_dir = archive_dir
        self.corpus_dir = corpus_dir
        self.rate_limiter = rate_limiter or SlidingWindowRateLimiter(max_requests=120, window_seconds=60)
        self.login_guard = login_guard or LoginAttemptGuard(max_failures=5, lockout_seconds=300)
        self.security_config = security_config or load_security_config()
        self._csrf_tokens: dict[str, str] = {}
        self._audio_meta_submissions: list[dict[str, Any]] = []

    def _reviewer_registry_for(self, user: dict[str, Any]) -> ReviewerRegistry:
        reg = ReviewerRegistry()
        role = str(user["role"])
        reg.register(
            Reviewer(
                reviewer_id=user["user_id"],
                role=role,
                can_community_verify=role in {"admin", "reviewer"},
                can_mark_documented=role in {"admin", "researcher"},
            )
        )
        return reg

    def _check_csrf_if_cookie(self, method: str, from_cookie: bool, token: str | None, headers: dict[str, str] | None) -> None:
        if method == "POST" and from_cookie:
            supplied = _header(headers, "X-CSRF-Token")
            expected = self._csrf_tokens.get(token or "")
            if not verify_csrf_token(supplied, expected):
                raise AccessDeniedError("Missing or invalid X-CSRF-Token for cookie-authenticated request.")

    def _authenticate(self, reg: UserRegistry, method: str, headers: dict[str, str] | None, permission: str | None = None) -> dict[str, Any]:
        token, from_cookie = _extract_auth(headers)
        self._check_csrf_if_cookie(method, from_cookie, token, headers)
        if permission:
            return authorize_token(Authenticator(reg), token, permission)
        return Authenticator(reg).authenticate_token(token)

    def handle_request(
        self,
        method: str,
        raw_path: str,
        *,
        headers: dict[str, str] | None = None,
        body: dict[str, Any] | None = None,
        client_ip: str = "127.0.0.1",
    ) -> tuple[int, str, Any]:
        """Dispatch request -> ``(status_code, content_type, payload)``."""
        extra_headers: dict[str, str] = {}
        return self._dispatch(method, raw_path, headers=headers, body=body, client_ip=client_ip, extra_headers=extra_headers)

    def handle_request_with_headers(
        self,
        method: str,
        raw_path: str,
        *,
        headers: dict[str, str] | None = None,
        body: dict[str, Any] | None = None,
        client_ip: str = "127.0.0.1",
    ) -> tuple[int, str, Any, dict[str, str]]:
        """Dispatch request returning optional extra headers (e.g., ``Set-Cookie`` / ``Retry-After``)."""
        extra_headers: dict[str, str] = {}
        code, ctype, payload = self._dispatch(
            method, raw_path, headers=headers, body=body, client_ip=client_ip, extra_headers=extra_headers
        )
        return code, ctype, payload, extra_headers

    def _dispatch(
        self,
        method: str,
        raw_path: str,
        *,
        headers: dict[str, str] | None,
        body: dict[str, Any] | None,
        client_ip: str,
        extra_headers: dict[str, str],
    ) -> tuple[int, str, Any]:
        parsed = urlparse(raw_path)
        path = parsed.path.rstrip("/") or "/"
        qs = parse_qs(parsed.query)
        token, from_cookie = _extract_auth(headers)
        data = body or {}

        if method == "OPTIONS":
            return 204, "text/plain", ""

        # Rate limit check
        allowed, retry_after = self.rate_limiter.allow(f"{client_ip}:{path}")
        if not allowed:
            extra_headers["Retry-After"] = str(retry_after)
            return 429, "application/json", {"error": "Rate limit exceeded.", "code": "rate_limited"}

        if method == "GET" and path == "/":
            return 200, "text/html; charset=utf-8", render_portal_html()

        try:
            if method == "GET" and path == "/api/health":
                return 200, "application/json", {"status": "ok", "version": "0.7.0"}

            if method == "POST" and path == "/api/auth/login":
                username = str(data.get("username") or "").strip()
                password = str(data.get("password") or "")
                if not username or not password:
                    return 400, "application/json", {"error": "username and password required", "code": "bad_request"}
                lock_key = f"{client_ip}:{username.casefold()}"
                locked, retry_s = self.login_guard.check_locked(lock_key)
                if locked:
                    extra_headers["Retry-After"] = str(retry_s)
                    return 429, "application/json", {"error": "Account temporarily locked due to failed attempts.", "code": "login_locked"}
                with UserRegistry(self.auth_db_path) as reg:
                    try:
                        res = Authenticator(reg).login(username, password)
                    except AuthenticationError:
                        self.login_guard.record_failure(lock_key)
                        raise
                self.login_guard.reset(lock_key)
                csrf = generate_csrf_token()
                self._csrf_tokens[res["token"]] = csrf
                res["csrf_token"] = csrf
                if data.get("use_cookie"):
                    cookie_flags = "HttpOnly; SameSite=Strict; Path=/"
                    if self.security_config.get("cookie_secure"):
                        cookie_flags += "; Secure"
                    extra_headers["Set-Cookie"] = f"swangla_session={res['token']}; {cookie_flags}"
                return 200, "application/json", res

            if method == "POST" and path == "/api/auth/logout":
                self._check_csrf_if_cookie(method, from_cookie, token, headers)
                with UserRegistry(self.auth_db_path) as reg:
                    ok = Authenticator(reg).logout(token or "")
                self._csrf_tokens.pop(token or "", None)
                clear_flags = "Max-Age=0; HttpOnly; SameSite=Strict; Path=/"
                if self.security_config.get("cookie_secure"):
                    clear_flags += "; Secure"
                extra_headers["Set-Cookie"] = f"swangla_session=; {clear_flags}"
                return 200, "application/json", {"revoked": ok}

            if method == "GET" and path == "/api/stats/summary":
                hist = DictionaryStore(self.dictionary_path).load()
                fw_path = Path(self.fieldwork_db_path) if self.fieldwork_db_path else default_fieldwork_db_path()
                if fw_path.exists():
                    with FieldworkSessionManager(fw_path) as fw:
                        vocab_list = fw.list_vocab()
                        fw_vocab = len(vocab_list)
                        fw_sents = len(fw.list_sentences())
                        fw_verified = sum(1 for v in vocab_list if v.verification_status == "community_verified")
                else:
                    fw_vocab = 0
                    fw_sents = 0
                    fw_verified = 0
                return 200, "application/json", {
                    "historical_entries": len(hist),
                    "historical_manchati_pattani": sum(1 for e in hist if e.variety_scope == "general_manchati_pattani"),
                    "historical_chamba_lahuli": sum(1 for e in hist if e.variety_scope == "chamba_lahuli"),
                    "fieldwork_vocab_submissions": fw_vocab,
                    "fieldwork_sentence_submissions": fw_sents,
                    "audio_metadata_submissions": len(self._audio_meta_submissions),
                    "community_verified_entries": sum(1 for e in hist if e.verification_status == "community_verified") + fw_verified,
                    "asr_model_status": ASR_MODEL_STATUS,
                    "pronunciation_scoring_status": PRONUNCIATION_SCORING_STATUS,
                }

            if method == "GET" and path == "/api/dictionary":
                q = qs.get("q", [""])[0]
                variety = qs.get("variety", [None])[0] or None
                entries = search_entries(
                    DictionaryStore(self.dictionary_path).load(),
                    q,
                    variety_scope=variety,
                )
                return 200, "application/json", _paginate([e.to_dict() for e in entries], qs)

            if method == "GET" and path.startswith("/api/dictionary/"):
                entry_id = path.split("/api/dictionary/", 1)[1]
                store = DictionaryStore(self.dictionary_path)
                store.load()
                entry = store.get(entry_id)
                if entry is None:
                    return 404, "application/json", {"error": f"Entry '{entry_id}' not found.", "code": "not_found"}
                return 200, "application/json", entry.to_dict()

            if method == "POST" and path == "/api/submissions/word":
                with UserRegistry(self.auth_db_path) as reg:
                    user = self._authenticate(reg, method, headers, "submission.create")
                with FieldworkSessionManager(self.fieldwork_db_path) as fw:
                    sub = VocabularyCollector().create(
                        submission_id=fw.next_vocab_id(),
                        original_spelling=str(data.get("original_spelling") or ""),
                        variety_scope=str(data.get("variety_scope") or "unknown"),
                        consent_granted=bool(data.get("consent_granted")),
                        roman_transliteration=data.get("roman_transliteration"),
                        devanagari=data.get("devanagari"),
                        english=data.get("english"),
                        hindi=data.get("hindi"),
                        village=data.get("village"),
                        pos=data.get("pos"),
                        example_sentence=data.get("example_sentence"),
                        example_translation=data.get("example_translation"),
                        speaker_pronunciation=data.get("speaker_pronunciation"),
                        speaker_id=user["user_id"],
                        contributor_display_name=user.get("display_name"),
                        public_attribution_allowed=bool(data.get("public_attribution_allowed", False)),
                        source_note=data.get("source_note"),
                    )
                    sid = fw.add_vocab(sub)
                with ReviewQueue(self.review_db_path) as rq:
                    queued = rq.enqueue(item_id=sid, item_type="word", payload=sub.public_dict(), actor_id=user["user_id"])
                return 201, "application/json", queued

            if method == "POST" and path == "/api/submissions/sentence":
                with UserRegistry(self.auth_db_path) as reg:
                    user = self._authenticate(reg, method, headers, "submission.create")
                with FieldworkSessionManager(self.fieldwork_db_path) as fw:
                    sub = SentenceCollector().create(
                        submission_id=fw.next_sentence_id(),
                        native_text=str(data.get("native_text") or ""),
                        variety_scope=str(data.get("variety_scope") or "unknown"),
                        consent_granted=bool(data.get("consent_granted")),
                        roman_transliteration=data.get("roman_transliteration"),
                        devanagari=data.get("devanagari"),
                        english_translation=data.get("english_translation"),
                        hindi_translation=data.get("hindi_translation"),
                        village=data.get("village"),
                        speaker_id=user["user_id"],
                        contributor_display_name=user.get("display_name"),
                        public_attribution_allowed=bool(data.get("public_attribution_allowed", False)),
                        source_note=data.get("source_note"),
                    )
                    sid = fw.add_sentence(sub)
                with ReviewQueue(self.review_db_path) as rq:
                    queued = rq.enqueue(item_id=sid, item_type="sentence", payload=sub.public_dict(), actor_id=user["user_id"])
                return 201, "application/json", queued

            if method == "POST" and path == "/api/submissions/audio":
                with UserRegistry(self.auth_db_path) as reg:
                    user = self._authenticate(reg, method, headers, "submission.create")
                if not data.get("consent_granted"):
                    return 400, "application/json", {"error": "Explicit speaker consent_granted=True required.", "code": "bad_request"}
                target_id = str(data.get("target_id") or "").strip()
                fmt = str(data.get("format") or "").strip().lower()
                if not target_id or fmt not in {"wav", "flac"}:
                    return 400, "application/json", {"error": "Valid target_id and format ('wav' or 'flac') required.", "code": "bad_request"}
                rec = {
                    "audio_submission_id": f"AUD-{len(self._audio_meta_submissions) + 1:06d}",
                    "target_id": target_id,
                    "format": fmt,
                    "variety_scope": str(data.get("variety_scope") or "unknown"),
                    "speaker_attribution": (
                        user.get("display_name")
                        if data.get("public_attribution_allowed") and user.get("display_name")
                        else "Anonymous contributor"
                    ),
                    "quality_rating": data.get("quality_rating"),
                    "consent_granted": True,
                    "review_status": "pending_review",
                    "asr_model_status": ASR_MODEL_STATUS,
                }
                self._audio_meta_submissions.append(rec)
                return 201, "application/json", rec

            if method == "GET" and path == "/api/submissions/mine":
                with UserRegistry(self.auth_db_path) as reg:
                    user = self._authenticate(reg, method, headers)
                fw_path = Path(self.fieldwork_db_path) if self.fieldwork_db_path else default_fieldwork_db_path()
                if fw_path.exists():
                    with FieldworkSessionManager(fw_path) as fw:
                        vocab = [v.public_dict() for v in fw.list_vocab() if v.speaker_id == user["user_id"]]
                        sents = [s.public_dict() for s in fw.list_sentences() if s.speaker_id == user["user_id"]]
                else:
                    vocab = []
                    sents = []
                return 200, "application/json", {"vocabulary": vocab, "sentences": sents}

            if method == "GET" and path == "/api/reviews/pending":
                with UserRegistry(self.auth_db_path) as reg:
                    self._authenticate(reg, method, headers, "review.read")
                with ReviewQueue(self.review_db_path) as rq:
                    items = rq.list_pending()
                return 200, "application/json", _paginate(items, qs)

            if method == "POST" and path.startswith("/api/reviews/"):
                item_id = path.split("/api/reviews/", 1)[1]
                action = str(data.get("action") or "")
                target_status = str(data.get("target_status") or "community_verified")
                needed_perm = "review.decide"
                if action == "approve" and target_status == "community_verified":
                    needed_perm = "review.community_verify"
                elif action == "approve" and target_status == "documented":
                    needed_perm = "review.mark_documented"
                with UserRegistry(self.auth_db_path) as reg:
                    user = self._authenticate(reg, method, headers, needed_perm)
                rev_reg = self._reviewer_registry_for(user)
                with ReviewQueue(self.review_db_path, reviewers=rev_reg) as rq:
                    if action == "approve":
                        res = rq.approve(item_id, reviewer_id=user["user_id"], target_status=target_status, comment=data.get("comment"))
                    elif action == "reject":
                        res = rq.reject(item_id, reviewer_id=user["user_id"], comment=str(data.get("comment") or ""))
                    elif action == "correct":
                        res = rq.request_correction(item_id, reviewer_id=user["user_id"], comment=str(data.get("comment") or ""))
                    else:
                        return 400, "application/json", {"error": "Invalid action", "code": "bad_request"}
                    matched = [r for r in rq.list_all() if r["item_id"] == item_id]
                if action == "approve" and matched:
                    fw_path = Path(self.fieldwork_db_path) if self.fieldwork_db_path else default_fieldwork_db_path()
                    if fw_path.exists():
                        with FieldworkSessionManager(fw_path) as fw:
                            fw.try_update_status(item_id, str(matched[0]["item_type"]), target_status)
                return 200, "application/json", res

            if method == "POST" and path == "/api/promotions/preview":
                with UserRegistry(self.auth_db_path) as reg:
                    user = self._authenticate(reg, method, headers, "promotion.preview")
                item_id = str(data.get("item_id") or "").strip()
                promoter = SubmissionPromoter(
                    dictionary_db_path=self.dictionary_db_path,
                    review_db_path=self.review_db_path,
                    promotion_db_path=self.promotion_db_path,
                    corpus_dir=self.corpus_dir,
                )
                return 200, "application/json", promoter.preview(item_id, user=user)

            if method == "POST" and path == "/api/promotions/execute":
                with UserRegistry(self.auth_db_path) as reg:
                    user = self._authenticate(reg, method, headers, "promotion.execute")
                item_id = str(data.get("item_id") or "").strip()
                promoter = SubmissionPromoter(
                    dictionary_db_path=self.dictionary_db_path,
                    review_db_path=self.review_db_path,
                    promotion_db_path=self.promotion_db_path,
                    corpus_dir=self.corpus_dir,
                )
                return 200, "application/json", promoter.promote(item_id, user=user)

            if method == "GET" and path == "/api/villages/stats":
                rep = VillageDialectResearch(
                    dictionary_path=self.dictionary_path, fieldwork_db_path=self.fieldwork_db_path
                ).village_stats()
                return 200, "application/json", rep

            if method == "GET" and path == "/api/dialects/compare":
                va = qs.get("variety_a", ["general_manchati_pattani"])[0]
                vb = qs.get("variety_b", ["chamba_lahuli"])[0]
                rep = DialectComparator(self.dictionary_path).compare(va, vb)
                return 200, "application/json", rep

            if method == "GET" and path == "/api/reports/quality":
                with UserRegistry(self.auth_db_path) as reg:
                    self._authenticate(reg, method, headers, "reports.read")
                rep = generate_quality_report(
                    dictionary_path=self.dictionary_path,
                    fieldwork_db_path=self.fieldwork_db_path,
                    review_db_path=self.review_db_path,
                    audio_links=self.audio_links,
                )
                return 200, "application/json", rep

            if method == "GET" and path == "/api/audio":
                consented = [
                    r.public_dict()
                    for r in self.audio_links._links.values()
                    if r.consent_granted
                ] + [m for m in self._audio_meta_submissions if m.get("consent_granted")]
                return 200, "application/json", {
                    "asr_model_status": ASR_MODEL_STATUS,
                    "pronunciation_scoring_status": PRONUNCIATION_SCORING_STATUS,
                    **_paginate(consented, qs),
                }

            if method == "GET" and path == "/api/archive":
                st = CulturalArchive(self.archive_dir).stats()
                return 200, "application/json", st

            return 404, "application/json", {"error": f"Route not found: {method} {path}", "code": "not_found"}

        except AuthenticationError as exc:
            return 401, "application/json", {"error": str(exc), "code": "unauthorized"}
        except (AccessDeniedError, AuthorizationError) as exc:
            return 403, "application/json", {"error": str(exc), "code": "forbidden"}
        except (FieldworkError, VerificationWorkflowError, PromotionError, ValueError) as exc:
            return 400, "application/json", {"error": str(exc), "code": "bad_request"}
        except Exception:
            return 500, "application/json", {"error": "Internal server error.", "code": "internal_error"}
