"""Dictionary quality audit, provenance checks, and summary statistics."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..unicode_utils import is_nfc
from .duplicates import find_duplicates
from .models import DictionaryEntry, SOURCED_STATUSES, VALID_VERIFICATION_STATUSES
from .store import load_sources_registry

NEIGHBOUR_LANGUAGE_TERMS = (
    "bunan",
    "gahri",
    "tinani",
    "tinan",
    "rangloi",
    "tibetan",
    "bhoti",
    "bodh",
)


@dataclass
class AuditResult:
    """Result of auditing a dictionary against schema and linguistic rules."""

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        """Return True if zero blocking errors were found."""
        return len(self.errors) == 0


def compute_stats(entries: list[DictionaryEntry]) -> dict[str, Any]:
    """Compute descriptive counts across verification, variety, source, and fields."""
    status_counts = Counter(e.verification_status for e in entries)
    for status in VALID_VERIFICATION_STATUSES:
        status_counts.setdefault(status, 0)

    return {
        "total_entries": len(entries),
        "by_verification_status": dict(sorted(status_counts.items())),
        "by_variety_scope": dict(sorted(Counter(e.variety_scope for e in entries).items())),
        "by_source_id": dict(
            sorted(Counter(e.source_id or "none" for e in entries).items())
        ),
        "by_pos": dict(
            sorted(Counter(e.pos or "unspecified" for e in entries).items())
        ),
        "with_english": sum(1 for e in entries if e.english),
        "with_hindi": sum(1 for e in entries if e.hindi),
        "with_ipa": sum(1 for e in entries if e.ipa),
        "with_pos": sum(1 for e in entries if e.pos),
        "swangla_specific_count": sum(
            1 for e in entries if e.variety_scope == "swangla_specific"
        ),
        "general_manchati_pattani_count": sum(
            1 for e in entries if e.variety_scope == "general_manchati_pattani"
        ),
        "chamba_lahuli_count": sum(
            1 for e in entries if e.variety_scope == "chamba_lahuli"
        ),
    }


def audit_dictionary(
    entries: list[DictionaryEntry],
    *,
    sources_path: Path | str | None = None,
) -> AuditResult:
    """Run integrity, attribution, licensing, Unicode, and contamination checks."""
    registry = load_sources_registry(sources_path)
    errors: list[str] = []
    warnings: list[str] = []

    for entry in entries:
        try:
            entry.validate()
        except Exception as exc:  # pragma: no cover - defensive guard
            errors.append(str(exc))
            continue

        if entry.verification_status == "ai_suggested":
            errors.append(
                f"Entry '{entry.id}': 'ai_suggested' entries must remain in "
                "data/ai_suggestions.json and not in data/dictionary.json."
            )

        if not is_nfc(entry.headword):
            warnings.append(
                f"Entry '{entry.id}': headword '{entry.headword}' is not NFC-normalized."
            )

        if entry.source_id:
            meta = registry.get(entry.source_id)
            if meta is None:
                errors.append(
                    f"Entry '{entry.id}': source_id '{entry.source_id}' not found in sources.json."
                )
            elif not meta.get("redistributable", False):
                errors.append(
                    f"Entry '{entry.id}': source_id '{entry.source_id}' is marked "
                    "non-redistributable in sources.json."
                )
        elif entry.verification_status in SOURCED_STATUSES:
            errors.append(
                f"Entry '{entry.id}': missing source_id for status '{entry.verification_status}'."
            )

        if entry.variety_scope in {"general_manchati_pattani", "chamba_lahuli"}:
            # Informational only: ensures honest variety attribution is surfaced.
            pass
        elif entry.variety_scope == "swangla_specific" and not entry.dialect_notes:
            warnings.append(
                f"Entry '{entry.id}': labeled 'swangla_specific' without explanatory dialect_notes."
            )

        if entry.ipa is None:
            warnings.append(
                f"Entry '{entry.id}' ({entry.headword}): no verified IPA supplied by source."
            )

        notes_low = entry.dialect_notes.casefold()
        for term in NEIGHBOUR_LANGUAGE_TERMS:
            if term in notes_low and "not " not in notes_low and "distinct" not in notes_low and "compare" not in notes_low:
                warnings.append(
                    f"Entry '{entry.id}': dialect_notes mention '{term}'; verify no cross-language mixing."
                )

    dups = find_duplicates(entries)
    for dup_id in sorted(dups.duplicate_ids):
        errors.append(f"Duplicate entry ID detected: '{dup_id}'.")
    for (hw_key, variety), ids in sorted(dups.duplicate_headwords_same_variety.items()):
        warnings.append(
            f"Potential duplicate headword '{hw_key}' within '{variety}': {ids}."
        )
    for hw_key, pairs in sorted(dups.cross_variety_headwords.items()):
        warnings.append(
            f"Headword '{hw_key}' appears across multiple varieties (kept separate): {pairs}."
        )

    stats = compute_stats(entries)
    return AuditResult(errors=errors, warnings=warnings, stats=stats)
