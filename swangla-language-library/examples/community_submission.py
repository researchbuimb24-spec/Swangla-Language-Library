"""Example: in-memory/temp-DB fieldwork + auth + review + promotion flow (no repo mutation)."""

import tempfile
from pathlib import Path

from swangla.auth import Authenticator, UserRegistry
from swangla.fieldwork import FieldworkSessionManager, VocabularyCollector
from swangla.verification import ReviewQueue, Reviewer, ReviewerRegistry

with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    # 1. Create a persistent researcher account (hashed via scrypt)
    with UserRegistry(t / "auth.db") as users:
        users.create_user(user_id="rev-demo", username="demo_reviewer", password="demo-password-123", role="reviewer")
        session = Authenticator(users).login("demo_reviewer", "demo-password-123")
        print("Authenticated role:", session["user"]["role"])

    # 2. Collect a clearly synthetic demonstration submission in a temp DB
    sub = VocabularyCollector().create(
        original_spelling="DEMO_ENTRY",
        variety_scope="swangla_specific",
        consent_granted=True,
        public_attribution_allowed=False,
        contributor_display_name="Redacted Demo Name",
    )
    print("Public view attribution:", sub.public_dict()["contributor_display_name"])

    with FieldworkSessionManager(t / "fw.db") as fw:
        sid = fw.add_vocab(sub)
    revs = ReviewerRegistry()
    revs.register(Reviewer(reviewer_id="rev-demo", role="reviewer", can_community_verify=True))
    with ReviewQueue(t / "rq.db", reviewers=revs) as rq:
        rq.enqueue(item_id=sid, item_type="word", payload=sub.public_dict())
        print("Pending count:", len(rq.list_pending()))
