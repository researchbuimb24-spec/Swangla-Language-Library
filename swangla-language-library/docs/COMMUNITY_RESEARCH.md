# Community Research Contribution Workflow (`swangla.community`)

Implemented in `swangla/community/workflow.py` (`CommunitySubmissionStore`), backed by SQLite with immutable audit history.

## Capabilities
- Native-speaker submissions for `word`, `sentence`, `conversation`, and `audio` records.
- Audio attachment registration computing **SHA-256 checksums** and storing duration/URI metadata without bloating Git with raw audio binaries.
- Dialect and village-origin tagging (`VALID_VARIETY_SCOPES`).
- Reviewer actions:
  - `approve()` transitions to `approved_community_verified` (requires `reviewer_id` and recorded consent).
  - `reject()` transitions to `rejected` (mandatory `reason`).
- **Privacy & consent guard:** Submissions require explicit `consent_granted=True`. `public_view()` redacts contributor names to `"Anonymous contributor"` unless `public_attribution_allowed=True`.
- **Version history:** Every submit/approve/reject event appends an immutable row to `submission_history` with timestamp, actor, version, and snapshot.
