from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class NichePlanGenerateRequest(BaseModel):
    planning_date: str
    max_niches: int = Field(default=10, ge=1, le=10)


class NicheRecommendation(BaseModel):
    name: str
    score: float
    reasons: List[str]


class NichePlanResponse(BaseModel):
    plan_id: str
    status: str
    recommended_niches: List[NicheRecommendation]


class NichePlanApproveRequest(BaseModel):
    approved_niches: List[str]
    notes: str | None = None


class NichePlanApproveResponse(BaseModel):
    plan_id: str
    status: str
    approved_niches: List[str]
