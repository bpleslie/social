from __future__ import annotations

from collections import defaultdict
from typing import Any

from evals.scorers import SCORER_REGISTRY


def _safe_rate(numerator: float, denominator: float) -> float:
    return (numerator / denominator) if denominator else 0.0


def score_shadow_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    case_results: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []

    total_tool_calls = 0
    total_retries = 0
    total_latency_ms = 0.0
    total_cost_usd = 0.0

    by_variant: dict[str, dict[str, float]] = defaultdict(lambda: {"total": 0.0, "passed": 0.0})

    for row in records:
        task_name = str(row.get("task_name", "")).strip()
        if not task_name:
            continue

        scorer = SCORER_REGISTRY.get(task_name)
        if scorer is None:
            failures.append(
                {
                    "shadow_id": str(row.get("id", "unknown")),
                    "trace_id": str(row.get("trace_id", "unknown")),
                    "task_name": task_name,
                    "failure_type": "scorer_missing",
                    "reasons": [f"missing_scorer:{task_name}"],
                }
            )
            continue

        expected = row.get("expected_payload", {})
        actual = row.get("output_payload", {})
        task_spec = {
            "required_output_fields": expected.get("must_include_fields", []),
            "constraints": {
                "banned_terms": expected.get("banned_terms", []),
                "min_reasons": 1,
                "max_reasons": 5,
            },
        }

        score = scorer(
            case_id=str(row.get("id", "unknown")),
            task_name=task_name,
            task_spec=task_spec,
            expected=expected,
            actual=actual,
        )

        case_result = {
            "shadow_id": str(row.get("id", "unknown")),
            "trace_id": str(row.get("trace_id", "unknown")),
            "task_name": task_name,
            "route_variant": str(row.get("route_variant", "control")),
            "passed": bool(score.passed),
            "score": float(score.score),
            "reasons": list(score.reasons),
            "tool_calls": int(row.get("tool_calls", 0) or 0),
            "retries": int(row.get("retries", 0) or 0),
            "latency_ms": float(row.get("latency_ms", 0.0) or 0.0),
            "cost_usd": float(row.get("cost_usd", 0.0) or 0.0),
        }
        case_results.append(case_result)

        variant = case_result["route_variant"]
        by_variant[variant]["total"] += 1.0
        if case_result["passed"]:
            by_variant[variant]["passed"] += 1.0
        else:
            failures.append(
                {
                    "shadow_id": case_result["shadow_id"],
                    "trace_id": case_result["trace_id"],
                    "task_name": case_result["task_name"],
                    "failure_type": "score_failed",
                    "reasons": case_result["reasons"],
                }
            )

        total_tool_calls += case_result["tool_calls"]
        total_retries += case_result["retries"]
        total_latency_ms += case_result["latency_ms"]
        total_cost_usd += case_result["cost_usd"]

    total_records = len(case_results)
    passed_records = sum(1 for result in case_results if result["passed"])

    retry_efficiency = 1.0 - _safe_rate(float(total_retries), float(total_tool_calls + total_retries))
    trajectory = {
        "avg_tool_calls": _safe_rate(float(total_tool_calls), float(total_records)),
        "avg_retries": _safe_rate(float(total_retries), float(total_records)),
        "avg_latency_ms": _safe_rate(total_latency_ms, float(total_records)),
        "avg_cost_usd": _safe_rate(total_cost_usd, float(total_records)),
        "retry_efficiency": retry_efficiency,
    }

    variant_summary = {
        key: {
            "total": int(values["total"]),
            "pass_rate": _safe_rate(values["passed"], values["total"]),
        }
        for key, values in by_variant.items()
    }

    return {
        "total_records": total_records,
        "passed_records": passed_records,
        "pass_rate": _safe_rate(float(passed_records), float(total_records)),
        "trajectory": trajectory,
        "variants": variant_summary,
        "case_results": case_results,
        "failures": failures,
    }
