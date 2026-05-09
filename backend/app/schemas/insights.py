from __future__ import annotations

from pydantic import BaseModel


class TopNiche(BaseModel):
    name: str
    avg_score: float


class TopTemplate(BaseModel):
    template_id: str
    win_rate: float


class InsightsSummaryResponse(BaseModel):
    period: str
    engagement_score_trend: list[float]
    top_niches: list[TopNiche]
    top_templates: list[TopTemplate]
