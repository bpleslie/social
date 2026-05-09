from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class DraftQueueItem(BaseModel):
    draft_id: str = Field(description="Draft identifier")
    niche: str
    format: Literal["reel", "carousel", "image"]
    hook: str
    status: Literal["pending_review", "approved", "rejected"]
    compliance_status: Literal["clear", "needs_review", "blocked"]
    created_at: str


class DraftQueueResponse(BaseModel):
    items: list[DraftQueueItem]
    total: int


class ApproveDraftResponse(BaseModel):
    draft_id: str
    status: Literal["approved"]


class RejectDraftRequest(BaseModel):
    reason: str


class RejectDraftResponse(BaseModel):
    draft_id: str
    status: Literal["rejected"]
    reason: str
