from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Literal


DraftStatus = Literal["pending_review", "approved", "rejected"]


@dataclass
class Draft:
    draft_id: str
    niche: str
    format: str
    hook: str
    status: DraftStatus
    compliance_status: str
    created_at: str
    rejection_reason: str | None = field(default=None)


class InMemoryDraftStore:
    def __init__(self) -> None:
        self._drafts: Dict[str, Draft] = {}
        # Pre-seed deterministic drafts for dev/test
        self._seed()

    def reset(self) -> None:
        self._drafts = {}
        self._seed()

    def _seed(self) -> None:
        for raw in [
            Draft(
                draft_id="dr_1",
                niche="AI Tools & Productivity",
                format="reel",
                hook="3 AI workflows to save 2 hours/day",
                status="pending_review",
                compliance_status="clear",
                created_at="2026-01-01T00:00:00Z",
            ),
            Draft(
                draft_id="dr_2",
                niche="Personal Finance",
                format="carousel",
                hook="5 money habits that change everything",
                status="pending_review",
                compliance_status="needs_review",
                created_at="2026-01-01T01:00:00Z",
            ),
        ]:
            self._drafts[raw.draft_id] = raw

    def get(self, draft_id: str) -> Draft:
        if draft_id not in self._drafts:
            raise KeyError(draft_id)
        return self._drafts[draft_id]

    def approve(self, draft_id: str) -> Draft:
        draft = self.get(draft_id)
        draft.status = "approved"
        return draft

    def reject(self, draft_id: str, reason: str) -> Draft:
        draft = self.get(draft_id)
        draft.status = "rejected"
        draft.rejection_reason = reason
        return draft


draft_store = InMemoryDraftStore()
