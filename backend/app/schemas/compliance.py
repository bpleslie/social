from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class ComplianceCheckResponse(BaseModel):
    draft_id: str
    compliance_status: Literal["clear", "needs_review", "blocked"]
    violations: list[str]
    reason: str
