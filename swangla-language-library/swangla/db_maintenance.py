"""SQLite schema versioning, explicit migrations, online backup/restore, and integrity."""

from __future__ import annotations

import shutil
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class DatabaseMaintenanceError(RuntimeError):
    """Raised when a migration, backup, restore, or integrity check fails."""


@dataclass(frozen=True)
class Migration:
    """Explicit reversible SQLite schema migration."""

    version: int
    description: str
    up_sql: str
    down_sql: str


def _ensure_version_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS schema_migrations ("
        "version INTEGER PRIMARY KEY, "
        "description TEXT NOT NULL, "
        "applied_at TEXT NOT NULL)"
    )
    conn.commit()


def current_schema_version(db_path: Path | str) -> int:
    conn = sqlite3.connect(str(db_path))
    try:
        _ensure_version_table(conn)
        row = conn.execute("SELECT MAX(version) FROM schema_migrations").fetchone()
        return int(row[0]) if row and row[0] is not None else 0
    finally:
        conn.close()


def apply_migrations(db_path: Path | str, migrations: list[Migration]) -> dict[str, Any]:
    """Apply pending migrations transactionally with rollback on error."""
    conn = sqlite3.connect(str(db_path))
    applied: list[int] = []
    try:
        conn.execute("PRAGMA foreign_keys=ON;")
        conn.execute("PRAGMA busy_timeout=5000;")
        _ensure_version_table(conn)
        existing = {
            int(r[0]) for r in conn.execute("SELECT version FROM schema_migrations").fetchall()
        }
        for mig in sorted(migrations, key=lambda m: m.version):
            if mig.version in existing:
                continue
            try:
                conn.execute("BEGIN")
                for stmt in (s.strip() for s in mig.up_sql.split(";") if s.strip()):
                    conn.execute(stmt)
                conn.execute(
                    "INSERT INTO schema_migrations (version, description, applied_at) VALUES (?, ?, ?)",
                    (mig.version, mig.description, datetime.now(timezone.utc).isoformat()),
                )
                conn.commit()
                applied.append(mig.version)
            except Exception as exc:
                conn.rollback()
                raise DatabaseMaintenanceError(
                    f"Migration v{mig.version} ({mig.description}) failed and was rolled back: {exc}"
                ) from exc
        return {"applied_versions": applied, "current_version": current_schema_version(db_path)}
    finally:
        conn.close()


def rollback_last_migration(db_path: Path | str, migrations: list[Migration]) -> dict[str, Any]:
    """Roll back the most recently applied migration transactionally."""
    by_ver = {m.version: m for m in migrations}
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute("PRAGMA foreign_keys=ON;")
        _ensure_version_table(conn)
        row = conn.execute("SELECT MAX(version) FROM schema_migrations").fetchone()
        if not row or row[0] is None:
            return {"rolled_back_version": None, "current_version": 0}
        ver = int(row[0])
        if ver not in by_ver:
            raise DatabaseMaintenanceError(f"No rollback definition found for migration v{ver}.")
        mig = by_ver[ver]
        try:
            conn.execute("BEGIN")
            for stmt in (s.strip() for s in mig.down_sql.split(";") if s.strip()):
                conn.execute(stmt)
            conn.execute("DELETE FROM schema_migrations WHERE version = ?", (ver,))
            conn.commit()
        except Exception as exc:
            conn.rollback()
            raise DatabaseMaintenanceError(f"Rollback of v{ver} failed: {exc}") from exc
        return {"rolled_back_version": ver, "current_version": current_schema_version(db_path)}
    finally:
        conn.close()


def verify_integrity(db_path: Path | str) -> dict[str, Any]:
    """Run SQLite PRAGMA integrity_check and foreign_key_check."""
    path = Path(db_path)
    if not path.exists():
        raise DatabaseMaintenanceError(f"Database not found: {path}")
    conn = sqlite3.connect(str(path))
    try:
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        fk_issues = conn.execute("PRAGMA foreign_key_check").fetchall()
        return {
            "path": str(path),
            "integrity": integrity,
            "foreign_key_issues": [list(r) for r in fk_issues],
            "ok": integrity == "ok" and len(fk_issues) == 0,
        }
    finally:
        conn.close()


def backup_sqlite(source_db: Path | str, backup_path: Path | str) -> Path:
    """Create a consistent online backup using SQLite's native backup API."""
    src_path = Path(source_db)
    if not src_path.exists():
        raise DatabaseMaintenanceError(f"Source DB not found: {src_path}")
    dst_path = Path(backup_path)
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    src = sqlite3.connect(str(src_path))
    dst = sqlite3.connect(str(dst_path))
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()
    return dst_path


def restore_sqlite(backup_path: Path | str, target_db: Path | str) -> dict[str, Any]:
    """Verify backup integrity before atomically restoring onto ``target_db``."""
    bkp = Path(backup_path)
    check = verify_integrity(bkp)
    if not check["ok"]:
        raise DatabaseMaintenanceError(f"Refusing to restore corrupt backup: {check}")
    tgt = Path(target_db)
    tgt.parent.mkdir(parents=True, exist_ok=True)
    tmp = tgt.with_suffix(tgt.suffix + ".restoring")
    shutil.copy2(bkp, tmp)
    tmp.replace(tgt)
    return {"restored_to": str(tgt), "integrity": check["integrity"]}
