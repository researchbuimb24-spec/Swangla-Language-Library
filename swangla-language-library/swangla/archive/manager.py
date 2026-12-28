"""Structured literature and cultural archive with copyright & consent guards."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from ..corpus.models import VALID_CORPUS_DIALECTS
from ..dictionary.store import default_data_dir

ARCHIVE_CATEGORIES: tuple[str, ...] = (
    "traditional_songs",
    "folk_stories",
    "oral_histories",
    "proverbs",
    "traditional_literature",
    "historical_texts",
    "educational_material",
    "community_books",
)

ALLOWED_COPYRIGHT_STATUSES: tuple[str, ...] = (
    "public_domain",
    "cc_by_4_0",
    "cc_by_sa_4_0",
    "community_permission_granted",
    "permission_pending_not_redistributable",
    "copyrighted_no_permission",
)


class ArchiveError(ValueError):
    """Raised on copyright, consent, provenance, or dialect violations."""


@dataclass
class ArchiveDocument:
    """Metadata and optional legally licensed text for a cultural archive item."""

    id: str
    category: str
    title: str
    dialect: str
    source_id: str | None
    copyright_status: str
    consent_granted: bool
    contributor_attribution: str | None = None
    public_attribution_allowed: bool = False
    language_text: str | None = None
    translation_english: str | None = None
    collection_date: str | None = None
    notes: str = ""

    def validate(self) -> None:
        if not self.id.strip() or not self.title.strip():
            raise ArchiveError("ArchiveDocument requires non-empty 'id' and 'title'.")
        if self.category not in ARCHIVE_CATEGORIES:
            raise ArchiveError(f"Unknown archive category '{self.category}'.")
        if self.dialect not in VALID_CORPUS_DIALECTS:
            raise ArchiveError(f"Invalid archive dialect '{self.dialect}'.")
        if self.copyright_status not in ALLOWED_COPYRIGHT_STATUSES:
            raise ArchiveError(f"Invalid copyright_status '{self.copyright_status}'.")
        if self.language_text and self.copyright_status in {
            "copyrighted_no_permission",
            "permission_pending_not_redistributable",
        }:
            raise ArchiveError(
                f"Document '{self.id}': cannot store full copyrighted text under "
                f"status '{self.copyright_status}'."
            )
        if self.language_text and not self.consent_granted and self.copyright_status != "public_domain":
            raise ArchiveError(
                f"Document '{self.id}': consent_granted=True is required for non-public-domain text."
            )

    def public_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if not (self.public_attribution_allowed and self.contributor_attribution):
            data["contributor_attribution"] = "Anonymous / unattributed"
        return data


class CulturalArchive:
    """Manages the 8 cultural/literature archive JSON manifests."""

    def __init__(self, archive_dir: Path | str | None = None) -> None:
        self.archive_dir = Path(archive_dir) if archive_dir else default_data_dir() / "archive"
        self.archive_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, category: str) -> Path:
        if category not in ARCHIVE_CATEGORIES:
            raise ArchiveError(f"Unknown archive category '{category}'.")
        return self.archive_dir / f"{category}.json"

    def initialize_empty(self) -> None:
        for cat in ARCHIVE_CATEGORIES:
            p = self._path(cat)
            if not p.exists():
                p.write_text(
                    json.dumps(
                        {
                            "metadata": {
                                "category": cat,
                                "count": 0,
                                "policy": (
                                    "Requires provenance, dialect metadata, copyright clearance, "
                                    "and contributor consent where applicable. No copyrighted "
                                    "books reproduced without permission."
                                ),
                            },
                            "documents": [],
                        },
                        ensure_ascii=False,
                        indent=2,
                    )
                    + "\n",
                    encoding="utf-8",
                )

    def load(self, category: str) -> list[ArchiveDocument]:
        p = self._path(category)
        if not p.exists():
            return []
        payload = json.loads(p.read_text(encoding="utf-8"))
        return [ArchiveDocument(**d) for d in payload.get("documents", [])]

    def add(self, doc: ArchiveDocument) -> Path:
        doc.validate()
        docs = self.load(doc.category)
        if any(d.id == doc.id for d in docs):
            raise ArchiveError(f"Duplicate archive document id '{doc.id}'.")
        docs.append(doc)
        p = self._path(doc.category)
        p.write_text(
            json.dumps(
                {
                    "metadata": {"category": doc.category, "count": len(docs)},
                    "documents": [d.public_dict() for d in docs],
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        return p

    def stats(self) -> dict[str, Any]:
        counts = {}
        total = 0
        by_copyright: Counter[str] = Counter()
        for cat in ARCHIVE_CATEGORIES:
            docs = self.load(cat)
            counts[cat] = len(docs)
            total += len(docs)
            by_copyright.update(d.copyright_status for d in docs)
        return {
            "total_documents": total,
            "by_category": counts,
            "by_copyright_status": dict(sorted(by_copyright.items())),
        }
