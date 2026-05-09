from __future__ import annotations

from pydantic import BaseModel


class MediaPredictionStatusResponse(BaseModel):
    provider: str
    generation_status: str
    asset_url: str
    provider_error: str
