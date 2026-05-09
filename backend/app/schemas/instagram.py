from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


AvailabilityStatus = Literal["taken", "likely_available", "unknown", "invalid"]


class InstagramHandleAvailabilityResponse(BaseModel):
    handle: str = Field(description="Normalized handle with leading @.")
    username: str = Field(description="Normalized username without leading @.")
    status: AvailabilityStatus
    is_available: bool | None = Field(
        default=None,
        description="True when likely available, False when taken, null when unknown/invalid.",
    )
    checked_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    source: str = Field(default="instagram_web_profile_info")
    rate_limited: bool = False
    detail: str | None = None
