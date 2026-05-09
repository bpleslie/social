from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


PublishingMode = Literal["manual_approval", "full_autonomous"]


class CreateAccountRequest(BaseModel):
    workspace_id: str
    platform: Literal["instagram"]
    handle: str = Field(
        min_length=2,
        max_length=31,
        pattern=r"^@[A-Za-z0-9._]+$",
        description="Instagram handle with leading @ and only letters, numbers, underscore, and period.",
    )
    publishing_mode: PublishingMode = "manual_approval"


class AccountResponse(BaseModel):
    id: str
    workspace_id: str
    platform: str
    handle: str
    status: str
    publishing_mode: PublishingMode
    is_enabled: bool
    created_at: str


class ListAccountsResponse(BaseModel):
    items: list[AccountResponse]
    total: int
    page: int = 1
    page_size: int = 25


class UpdateAccountRequest(BaseModel):
    publishing_mode: PublishingMode | None = None
    is_enabled: bool | None = None
