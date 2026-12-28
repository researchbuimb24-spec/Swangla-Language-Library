"""Consent-safe JSON/CSV exporters for fieldwork collections."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable


def export_collection_json(records: Iterable[Any], output_path: Path | str) -> Path:
    """Export public (privacy-redacted) dicts to UTF-8 JSON."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = [r.public_dict() if hasattr(r, "public_dict") else dict(r) for r in records]
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def export_collection_csv(records: Iterable[Any], output_path: Path | str) -> Path:
    """Export public (privacy-redacted) dicts to UTF-8 CSV."""
    rows = [r.public_dict() if hasattr(r, "public_dict") else dict(r) for r in records]
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        out.write_text("", encoding="utf-8")
        return out
    fields = list(rows[0].keys())
    with out.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return out


def export_verified_vocabulary(
    session_manager: Any,
    output_path: Path | str,
    *,
    fmt: str = "json",
) -> dict[str, Any]:
    """Export ONLY ``community_verified`` vocabulary submissions."""
    verified = session_manager.list_vocab(status="community_verified")
    if fmt == "json":
        path = export_collection_json(verified, output_path)
    elif fmt == "csv":
        path = export_collection_csv(verified, output_path)
    else:
        raise ValueError(f"Unsupported format '{fmt}'. Use 'json' or 'csv'.")
    return {"exported_count": len(verified), "output_path": str(path), "format": fmt}
