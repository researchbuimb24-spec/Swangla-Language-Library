"""Tests for v0.6.0 SQLite migrations, rollback, online backup, restore, and integrity."""

from __future__ import annotations

from pathlib import Path

from swangla.db_maintenance import (
    Migration,
    apply_migrations,
    backup_sqlite,
    current_schema_version,
    restore_sqlite,
    rollback_last_migration,
    verify_integrity,
)
from swangla.dictionary import default_sqlite_path


def test_backup_restore_and_migrations_on_temp_copy(tmp_path: Path) -> None:
    copy_db = tmp_path / "copy.db"
    backup_db = tmp_path / "backup.db"
    restored_db = tmp_path / "restored.db"

    backup_sqlite(default_sqlite_path(), copy_db)
    assert verify_integrity(copy_db)["ok"] is True

    migs = [
        Migration(
            version=1,
            description="Add research_notes table",
            up_sql="CREATE TABLE research_notes (id INTEGER PRIMARY KEY, note TEXT NOT NULL)",
            down_sql="DROP TABLE research_notes",
        ),
        Migration(
            version=2,
            description="Add index on research_notes",
            up_sql="CREATE INDEX idx_rn_note ON research_notes(note)",
            down_sql="DROP INDEX idx_rn_note",
        ),
    ]
    assert current_schema_version(copy_db) == 0
    res = apply_migrations(copy_db, migs)
    assert res["applied_versions"] == [1, 2]
    assert res["current_version"] == 2
    assert verify_integrity(copy_db)["ok"] is True

    # Idempotent re-apply
    assert apply_migrations(copy_db, migs)["applied_versions"] == []

    # Rollback v2 then v1
    r2 = rollback_last_migration(copy_db, migs)
    assert r2["rolled_back_version"] == 2
    assert r2["current_version"] == 1
    r1 = rollback_last_migration(copy_db, migs)
    assert r1["rolled_back_version"] == 1
    assert r1["current_version"] == 0

    # Online backup & restore
    backup_sqlite(copy_db, backup_db)
    restore_res = restore_sqlite(backup_db, restored_db)
    assert restore_res["integrity"] == "ok"
    assert verify_integrity(restored_db)["ok"] is True
