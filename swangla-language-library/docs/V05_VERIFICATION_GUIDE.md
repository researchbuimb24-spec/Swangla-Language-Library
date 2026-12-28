# Verification Workflow Guide (`swangla.verification`)

## Supported Statuses
- `community_verified` — requires authorized reviewer (`can_community_verify=True`) and recorded contributor consent.
- `documented` — requires authorized reviewer (`can_mark_documented=True`).
- `sourced_unverified` — default for imported published sources.
- `unverified` — default for newly collected field submissions.
- `ai_suggested` — **never** auto-promoted to `community_verified` or `documented`.

## Components
- **`ReviewerRegistry` / `Reviewer`**: Role-based access control (`AuthorizationError`).
- **`VerificationHistory` / `VerificationEvent`**: Append-only immutable history (`ImmutableHistoryError` on clear/delete).
- **`run_submission_quality_checks()`**: Duplicate candidate check (same variety only), source/license check vs. `sources.json`, consent guard, AI guard, missing-field reporting.
- **`ReviewQueue`**: SQLite-backed queue (`data/verification_queue.db`) with `enqueue()`, `list_pending()`, `approve()`, `reject()` (mandatory comment), `request_correction()`, and immutable `review_history`.
