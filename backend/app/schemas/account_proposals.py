from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


PublishingMode = Literal["manual_approval", "full_autonomous"]
RiskLevel = Literal["low", "medium", "high"]
ProposalStatus = Literal["proposed", "approved", "archived"]


class AccountProposalResponse(BaseModel):
    proposal_id: str
    created_at: str
    archived_at: str | None = None
    suggested_handle: str = Field(pattern=r"^@[A-Za-z0-9._]+$")
    primary_niche: str
    content_style: str
    voice: str
    publishing_mode: PublishingMode
    confidence: float = Field(ge=0.0, le=1.0)
    risk_level: RiskLevel
    status: ProposalStatus
    reasons: list[str]
    cta_preferences: list[str]
    banned_terms: list[str]
    banned_topics: list[str]
    preferred_formats: list[Literal["reel", "carousel"]]
    content_types: list[str]
    hook_styles: list[str]
    audience_personas: list[str]
    example_posts: list[str]
    example_captions: list[str]
    generated_samples: list[dict[str, object]]
    posts_per_niche: int


class GenerateAccountProposalsResponse(BaseModel):
    items: list[AccountProposalResponse]
    total: int
