from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class CaseScore:
    case_id: str
    task_name: str
    passed: bool
    score: float
    reasons: list[str]
    latency_ms: float = 0.0
    estimated_cost_usd: float = 0.0


def missing_fields(payload: dict[str, Any], required_fields: list[str]) -> list[str]:
    return [field for field in required_fields if field not in payload]
