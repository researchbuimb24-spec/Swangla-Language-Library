# Deployment Guide (v0.6.0)

## Local Research Server
```powershell
python -m swangla.cli serve --host 127.0.0.1 --port 8000
```

## Security & Production Notes
- The built-in server uses Python stdlib `ThreadingHTTPServer`, suitable for local research use or small internal teams.
- For public internet deployment, place it behind a TLS-terminating reverse proxy (e.g., nginx or Caddy), restrict CORS, add rate limiting, and consider migrating the router to an ASGI server (e.g., FastAPI + Uvicorn) and PostgreSQL if concurrent multi-writer load grows.
- Password hashing uses Python stdlib `hashlib.scrypt` (`N=16384, r=8, p=1`, random 16-byte salt, constant-time `hmac.compare_digest`). If deploying with external packages, `argon2-cffi` can be adopted in `swangla/auth/password_security.py`.
- Back up SQLite databases regularly using `swangla.db_maintenance.backup_sqlite()`.
