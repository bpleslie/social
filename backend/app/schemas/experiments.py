from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ExperimentSummaryItem(BaseModel):
    experiment_id: str = Field(description="Experiment identifier")
    axis: str = Field(description="Variable being tested")
    variant_a: str = Field(description="Control variant")
    variant_b: str = Field(description="Treatment variant")
    status: Literal["active", "completed"]
    confidence: float = Field(ge=0.0, le=1.0)
    recommendation: str


class ListExperimentsResponse(BaseModel):
    items: list[ExperimentSummaryItem]
    total_active: int
    total_completed: int
