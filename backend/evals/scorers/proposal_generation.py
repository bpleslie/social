from __future__ import annotations

import re
from typing import Any

from .base import CaseScore, missing_fields


HANDLE_PATTERN = re.compile(r"^@[A-Za-z0-9._]{1,29}$")


def score_proposal_generation_case(
    *,
    case_id: str,
    task_name: str,
    task_spec: dict[str, Any],
    expected: dict[str, Any],
    actual: dict[str, Any],
) -> CaseScore:
    reasons: list[str] = []
    score = 1.0

    required_fields = expected.get("must_include_fields") or task_spec.get("required_output_fields", [])
    missing = missing_fields(actual, required_fields)
    if missing:
        reasons.append(f"missing_fields:{','.join(missing)}")
        score -= 0.35

    handle = str(actual.get("suggested_handle", "")).strip()
    if handle and not HANDLE_PATTERN.match(handle):
        reasons.append("handle_format_invalid")
        score -= 0.25

    constraints = task_spec.get("constraints", {})
    min_reasons = int(constraints.get("min_reasons", 1))
    max_reasons = int(constraints.get("max_reasons", 5))
    actual_reasons = actual.get("reasons")
    if not isinstance(actual_reasons, list) or any(
        not isinstance(item, str) or not item.strip() for item in actual_reasons
    ):
        reasons.append("reasons_invalid")
        score -= 0.25
    else:
        reason_count = len(actual_reasons)
        if reason_count < min_reasons or reason_count > max_reasons:
            reasons.append("reasons_count_out_of_bounds")
            score -= 0.25

    banned_terms = {
        str(term).lower()
        for term in [*(expected.get("banned_terms", []) or []), *(constraints.get("banned_terms", []) or [])]
    }
    serialized = " ".join(str(value).lower() for value in actual.values())
    found_banned = [term for term in sorted(banned_terms) if term in serialized]
    if found_banned:
        reasons.append(f"banned_terms:{','.join(found_banned)}")
        score -= 0.6

    score = max(0.0, score)
    blocking_reasons = {
        "handle_format_invalid",
        "reasons_invalid",
        "reasons_count_out_of_bounds",
    }
    has_blocking = bool(missing or found_banned or any(reason in blocking_reasons for reason in reasons))
    passed = score >= 0.8 and not has_blocking

    if passed:
        reasons.append("pass")

    return CaseScore(
        case_id=case_id,
        task_name=task_name,
        passed=passed,
        score=score,
        reasons=reasons,
    )
