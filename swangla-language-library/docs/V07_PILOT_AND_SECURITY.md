# Pilot Deployment, Security & Recovery Guide (v0.7.0)

> **Important warning:** Do **not** expose Python's stdlib `ThreadingHTTPServer` directly to the public internet. Run locally on `127.0.0.1` or behind a TLS-terminating reverse proxy (nginx/Caddy) with external rate limiting and WAF controls. Independent security testing is required before any public launch.

## Environment Variables
- `SWANGLA_DATA_DIR` — override resolved `data/` directory path.
- `SWANGLA_CORS_ORIGINS` — comma-separated exact origins allowed (wildcard `*` rejected).
- `SWANGLA_COOKIE_SECURE=1` — set `Secure` flag on session cookies (requires HTTPS).
- `SWANGLA_TLS_ENABLED=1` — emit `Strict-Transport-Security` header (requires HTTPS proxy).
- `SWANGLA_MAX_REQUEST_BYTES` — request body cap (default `1048576` = 1 MiB).
- `SWANGLA_ADMIN_PASSWORD` / `SWANGLA_NEW_USER_PASSWORD` — non-interactive password input for onboarding CLI.

## Built-in Security Controls
- Sliding-window rate limiting (`429` + `Retry-After`).
- Failed login lockout (`5` failures → `300s` lockout, `429`).
- `HttpOnly; SameSite=Strict` session cookies + constant-time `X-CSRF-Token` validation (`403`) on cookie-authenticated `POST` requests.
- Security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Content-Security-Policy`, `Cache-Control: no-store` on API).
- Request body size limit (`413 Payload Too Large`).
- Generic `500` error responses without leaking stack traces or paths.

## Backup & Recovery
```python
from swangla.db_maintenance import backup_sqlite, restore_sqlite, verify_integrity

backup_sqlite("data/swangla.db", "backups/swangla_backup.db")
print(verify_integrity("backups/swangla_backup.db"))
# restore_sqlite("backups/swangla_backup.db", "data/swangla.db")
```
