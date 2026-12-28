"""Pre-verification quality checks: duplicates, source, consent, AI guard."""

from __future__ import annotations

from typing import Any

from ..dictionary import DictionaryStore, load_sources_registry
from ..unicode_utils import normalize_search_key


def run_submission_quality_checks(
    submission: dict[str, Any],
    *,
    existing_dictionary_path: str | None = None,
    sources_path: str | None = None,
    pending_items: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run non-destructive quality checks on a candidate submission payload."""
    issues: list[str] = []
    warnings: list[str] = []

    text = str(
        submission.get("original_spelling")
        or submission.get("headword")
        or submission.get("native_text")
        or ""
    ).strip()
    variety = str(submission.get("variety_scope") or "unknown")
    status = str(submission.get("verification_status") or "unverified")

    if not text:
        issues.append("Missing headword/original_spelling/native_text.")
    if not submission.get("consent_granted"):
        issues.append("Missing explicit contributor consent (consent_granted=True).")
    if status == "ai_suggested":
        issues.append("AI-suggested submissions cannot automatically enter verification as authentic records.")

    # Source validation
    source_id = submission.get("source_id")
    if source_id:
        registry = load_sources_registry(sources_path)
        meta = registry.get(source_id)
        if meta is None:
            issues.append(f"Unknown source_id '{source_id}' not in sources.json.")
        elif not meta.get("redistributable", False):
            issues.append(f"source_id '{source_id}' is marked non-redistributable in sources.json.")
    elif not submission.get("source_note"):
        warnings.append("Neither source_id nor source_note supplied.")

    # Duplicate check against historical dictionary (same variety only!)
    key = normalize_search_key(text)
    dup_ids: list[str] = []
    if key:
        for e in DictionaryStore(existing_dictionary_path).load():
            if e.variety_scope == variety and normalize_search_key(e.headword) == key:
                dup_ids.append(e.id)
        for p in pending_items or []:
            p_text = str(p.get("text") or "")
            if p.get("variety_scope") == variety and normalize_search_key(p_text) == key:
                dup_ids.append(str(p.get("item_id")))

    if dup_ids:
        warnings.append(f"Potential duplicate(s) within '{variety}': {dup_ids}")

    # Honest missing-field warnings (never filled!)
    for fld in ("hindi", "ipa", "pos"):
        if fld in submission and not submission.get(fld):
            warnings.append(f"Optional field '{fld}' is missing (preserved as None).")

    return {
        "ok": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "duplicate_candidates": dup_ids,
    }
