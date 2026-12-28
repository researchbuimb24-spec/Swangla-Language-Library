"""Grammar and typological feature accessors (WALS & Grambank, CC BY 4.0)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..dictionary.store import default_data_dir


def load_typology_data(path: Path | str | None = None) -> dict[str, Any]:
    """Load verified WALS (`ptt`) and Grambank (`patt1248`) feature tables."""
    target = Path(path) if path else default_data_dir() / "typology_patt1248.json"
    return json.loads(target.read_text(encoding="utf-8"))


def get_wals_features(path: Path | str | None = None) -> list[dict[str, Any]]:
    """Return WALS Online typological feature records for Pattani (`ptt`)."""
    return list(load_typology_data(path)["wals"])


def get_grambank_features(
    *,
    coded_only: bool = True,
    path: Path | str | None = None,
) -> list[dict[str, Any]]:
    """Return Grambank structural features for Pattani (`patt1248`)."""
    rows = list(load_typology_data(path)["grambank"])
    if coded_only:
        return [row for row in rows if row.get("value") != "?"]
    return rows


def get_word_order_summary(path: Path | str | None = None) -> dict[str, str]:
    """Return core word-order features extracted directly from WALS (`ptt`)."""
    wanted = {"81A", "82A", "83A", "85A", "86A", "87A", "88A", "89A", "90A", "143A"}
    return {
        row["parameter_id"]: f"{row['parameter']}: {row['value']}"
        for row in get_wals_features(path)
        if row["parameter_id"] in wanted
    }
