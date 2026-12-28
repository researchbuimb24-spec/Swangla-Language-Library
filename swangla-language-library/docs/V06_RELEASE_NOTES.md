# Release Notes — v0.6.0

## Summary
Integrates persistent authentication & RBAC, controlled submission promotion with rollback, SQLite maintenance/migrations, a REST API + responsive Research Portal web interface, developer examples, and release documentation.

## Preserved Guarantees
- All **147** historical LSI (1909) dictionary entries (`data/dictionary.json`, `data/swangla.db`) untouched (SHA-256 verified).
- All **34** historical corpus records untouched.
- Zero fabricated community contributions, reviewer accounts, audio recordings, or translations.
- Full backward compatibility with `from swangla.api import Dictionary` and all v0.1.0–v0.5.0 CLI commands.

## New Packages & Files
- `swangla/auth/` — persistent `UserRegistry`, `scrypt` `password_security`, `SessionManager`, `Authenticator`, `permissions`, `access_control`.
- `swangla/integration/` — `SubmissionPromoter`, `conflict_detector`, `dictionary_sync`, `corpus_sync`, `promotion_history`.
- `swangla/api/` — `Dictionary` facade (`facade.py`), `PortalApp` (`app.py`), HTML5 UI (`portal.py`), stdlib server (`server.py`).
- `swangla/db_maintenance.py` — schema versioning, forward/rollback migrations, online backup/restore, integrity checks.
- `examples/` — 5 executable examples running against real repository data / isolated temp DBs.
