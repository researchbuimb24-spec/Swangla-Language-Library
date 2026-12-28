# REST API Reference (v0.6.0)

All JSON errors follow `{"error": "<message>", "code": "<bad_request|unauthorized|forbidden|not_found>"}`.
List endpoints accept `?page=1&page_size=20` (max `page_size=100`).

| Method | Path | Auth / Permission | Description |
| --- | --- | --- | --- |
| `GET` | `/` | Public | Responsive HTML5 Research Portal (10 sections) |
| `GET` | `/api/health` | Public | Liveness & version (`0.6.0`) |
| `POST` | `/api/auth/login` | Public | Authenticate username/password; returns Bearer token |
| `POST` | `/api/auth/logout` | Token | Revoke active Bearer session token |
| `GET` | `/api/dictionary` | Public | Paginated dictionary search (`?q=&variety=&page=&page_size=`) |
| `GET` | `/api/dictionary/<id>` | Public | Single entry details (`404` if missing) |
| `POST` | `/api/submissions/word` | `submission.create` | Consented vocabulary field submission |
| `POST` | `/api/submissions/sentence` | `submission.create` | Consented sentence field submission |
| `GET` | `/api/reviews/pending` | `review.read` | Paginated pending review queue |
| `POST` | `/api/reviews/<item_id>` | `review.decide` + target perm | `approve`, `reject`, or `correct` |
| `GET` | `/api/villages/stats` | Public | Village collection counts |
| `GET` | `/api/dialects/compare` | Public | Compare two varieties without merging |
| `GET` | `/api/reports/quality` | `reports.read` | Historical vs fieldwork quality report |
| `GET` | `/api/audio` | Public | Consented, privacy-redacted audio metadata only |
| `GET` | `/api/archive` | Public | Cultural archive manifest statistics |
