from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


PublishingMode = Literal["manual_approval", "full_autonomous"]
RiskLevel = Literal["low", "medium", "high"]
FormatType = Literal["reel", "carousel"]


class AccountProposalPayload(BaseModel):
    suggested_handle: str = Field(
        min_length=2,
        max_length=31,
        pattern=r"^@[A-Za-z0-9._]+$",
        description="Instagram handle proposal with leading @.",
    )
    primary_niche: str = Field(min_length=2, max_length=120)
    content_style: str = Field(default="clean practical", min_length=2, max_length=120)
    voice: str = Field(default="light practical", min_length=2, max_length=120)
    publishing_mode: PublishingMode = "manual_approval"
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    risk_level: RiskLevel = "low"
    cta_preferences: list[str] = Field(default_factory=lambda: ["save this", "share with a friend"])
    banned_terms: list[str] = Field(default_factory=list)
    banned_topics: list[str] = Field(default_factory=list)
    preferred_formats: list[FormatType] = Field(default_factory=lambda: ["reel", "carousel"])
    posts_per_niche: int = Field(default=2, ge=1, le=6)


class MaterializeAccountConfigRequest(BaseModel):
    proposal: AccountProposalPayload
    create_account: bool = False


class CreatedAccountPreview(BaseModel):
    id: str
    workspace_id: str
    platform: str
    handle: str
    publishing_mode: PublishingMode


class MaterializedConfig(BaseModel):
    workspace_id: str
    account_id: str
    niche_defaults: list[str]
    brand_profile: dict[str, object]
    policy_profile: dict[str, object]
    publishing_mode: PublishingMode


class MaterializeAccountConfigResponse(BaseModel):
    account: CreatedAccountPreview | None
    materialized_config: MaterializedConfig
    daily_planning_job: dict[str, object]
    generation_job: dict[str, object]
    nightly_optimizer_job: dict[str, object]
    agent_inputs: dict[str, object]
