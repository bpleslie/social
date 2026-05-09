from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class CalendarSlot(BaseModel):
    slot_id: str
    draft_id: str
    scheduled_at: str = Field(description="ISO 8601 timestamp for posting time")
    status: Literal["scheduled", "published", "cancelled"]
    niche: str
    format: str


class CalendarResponse(BaseModel):
    items: list[CalendarSlot]
    total: int
