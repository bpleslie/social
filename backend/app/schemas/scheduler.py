from __future__ import annotations

from pydantic import BaseModel


class SchedulerSlot(BaseModel):
    format: str
    scheduled_at: str


class SchedulerRecommendationsResponse(BaseModel):
    slots: list[SchedulerSlot]
    generated_at: str


class OptimizerWeightsResponse(BaseModel):
    niches: dict[str, float]
    formats: dict[str, float]
    hook_styles: dict[str, float]
    updated_at: str
