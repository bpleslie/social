from __future__ import annotations

from typing import Any

from .base import CaseScore


def score_handle_availability_decision_case(
    *,
    case_id: str,
    task_name: str,
    task_spec: dict[str, Any],
    expected: dict[str, Any],
    actual: dict[str, Any],
) -> CaseScore:
    reasons: list[str] = []
    score = 1.0

    constraints = task_spec.get("constraints", {})
    valid_statuses = {
        str(item).strip().lower()
        for item in constraints.get("valid_status", ["taken", "likely_available", "unknown", "invalid"])
    }
    valid_sources = {
        str(item).strip().lower()
        for item in constraints.get(
            "valid_sources",
            ["provider_api", "profile_page_title", "manual_override", "unknown"],
        )
    }

    actual_status = str(actual.get("status", "")).strip().lower()
    actual_source = str(actual.get("source", "")).strip().lower()
    actual_is_available = actual.get("is_available")

    if actual_status and actual_status not in valid_statuses:
        reasons.append("status_invalid")
        score -= 0.35

    if actual_source and actual_source not in valid_sources:
        reasons.append("source_invalid")
        score -= 0.25

    expected_by_status = {
        "taken": False,
        "likely_available": True,
        "unknown": None,
        "invalid": None,
    }
    if actual_status in expected_by_status:
        desired = expected_by_status[actual_status]
        if actual_is_available is not desired:
            reasons.append("status_availability_inconsistent")
            score -= 0.35

    if expected.get("status") != actual.get("status"):
        reasons.append("status_mismatch")
        score -= 0.3

    if expected.get("is_available") != actual.get("is_available"):
        reasons.append("availability_mismatch")
        score -= 0.3

    score = max(0.0, score)
    passed = score >= 0.8 and not reasons
    if passed:
        reasons.append("pass")

    return CaseScore(
        case_id=case_id,
        task_name=task_name,
        passed=passed,
        score=score,
        reasons=reasons,
    )
