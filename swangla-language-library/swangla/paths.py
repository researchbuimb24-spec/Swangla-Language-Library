"""Reliable resource path resolver for editable, checkout, and wheel/sdist installs."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def _candidate_roots() -> list[Path]:
    roots: list[Path] = []
    env_dir = os.environ.get("SWANGLA_DATA_DIR")
    if env_dir:
        roots.append(Path(env_dir).expanduser().resolve())
    # Repository / editable checkout root (swangla/paths.py -> repo root)
    roots.append(Path(__file__).resolve().parents[1])
    # Installed wheel/sdist shared data location (pyproject [tool.setuptools.data-files])
    roots.append(Path(sys.prefix) / "share" / "swangla-language-library")
    return roots


def resolve_data_dir() -> Path:
    """Locate the ``data/`` directory across checkout, env override, and pip installs."""
    for root in _candidate_roots():
        if root.name == "data" and root.is_dir():
            return root
        candidate = root / "data"
        if candidate.is_dir() and (candidate / "dictionary.json").exists():
            return candidate
    # Fallback to standard repo path so clear FileNotFoundError messages appear
    return Path(__file__).resolve().parents[1] / "data"


def resolve_sources_path() -> Path:
    """Locate ``sources.json`` across checkout, env override, and pip installs."""
    for root in _candidate_roots():
        for candidate in (root / "sources.json", root.parent / "sources.json"):
            if candidate.is_file():
                return candidate
    return Path(__file__).resolve().parents[1] / "sources.json"
