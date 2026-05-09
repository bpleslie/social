from __future__ import annotations

from typing import Dict, Literal

from pydantic import BaseModel


class ValidatePostRequest(BaseModel):
    window: Literal["6h", "24h"]
    metrics: Dict[str, float]
    account_id: str = ""
    niche: str | None = None
    template_id: str | None = None


class ValidatePostResponse(BaseModel):
    post_run_id: str
    window: str
    engagement_score: float
    label: Literal["winner", "neutral", "underperformer"]
