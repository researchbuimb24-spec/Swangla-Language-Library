# Developer Guide (v0.6.0)

## Installation
```powershell
pip install -e ".[dev]"
```
Requires Python 3.10+. Runtime dependencies: **zero** (uses Python stdlib including `sqlite3`, `hashlib.scrypt`, `wave`, and `http.server.ThreadingHTTPServer`).

## Running the Examples
```powershell
python examples/dictionary_usage.py
python examples/nlp_analysis.py
python examples/dialect_comparison.py
python examples/community_submission.py
python examples/research_reports.py
```

## Public API Architecture
- Core facade: `from swangla import Dictionary` (or `from swangla.api import Dictionary`).
- Research portal API: `from swangla.api import PortalApp, run_server`.
- Auth & RBAC: `from swangla.auth import UserRegistry, Authenticator, require_permission`.
- Promotion bridge: `from swangla.integration import SubmissionPromoter`.
- DB maintenance: `from swangla.db_maintenance import apply_migrations, rollback_last_migration, backup_sqlite, restore_sqlite, verify_integrity`.
