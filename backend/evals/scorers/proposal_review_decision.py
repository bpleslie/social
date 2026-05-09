from __future__ import annotations

from typing import Any

from .base import CaseScore


def score_proposal_review_decision_case(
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
    allowed_decisions = {
        str(item).strip().lower()
        for item in constraints.get("allowed_decisions", ["approve", "reject", "request_changes"])
    }

    expected_decision = str(expected.get("decision", "")).strip().lower()
    actual_decision = str(actual.get("decision", "")).strip().lower()
    if actual_decision and actual_decision not in allowed_decisions:
        reasons.append("decision_invalid")
        score -= 0.5

    if expected_decision and actual_decision != expected_decision:
        reasons.append("decision_mismatch")
        score -= 0.4

    expected_reason_fragment = str(expected.get("reason_contains", "")).strip().lower()
    actual_reason = str(actual.get("reason", "")).strip().lower()
    if not actual_reason:
        reasons.append("reason_missing")
        score -= 0.3

    if actual_decision in {"reject", "request_changes"} and len(actual_reason) < 12:
        reasons.append("reason_insufficient_context")
        score -= 0.2

    if expected_reason_fragment and expected_reason_fragment not in actual_reason:
        reasons.append("reason_mismatch")
        score -= 0.2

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
