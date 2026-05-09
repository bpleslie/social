from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys
from typing import Any


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def _safe_rate(numerator: int, denominator: int) -> float:
    return (numerator / denominator) if denominator else 0.0


def _compute_scoped_stats(run: dict[str, Any]) -> dict[str, dict[str, dict[str, float]]]:
    tag_counts: dict[str, int] = defaultdict(int)
    tag_passes: dict[str, int] = defaultdict(int)
    task_counts: dict[str, int] = defaultdict(int)
    task_passes: dict[str, int] = defaultdict(int)

    for case in run.get("case_results", []):
        task_name = str(case.get("task_name", "")).strip()
        passed = bool(case.get("passed", False))
        tags = case.get("tags", [])

        if task_name:
            task_counts[task_name] += 1
            if passed:
                task_passes[task_name] += 1

        if isinstance(tags, list):
            for tag in tags:
                if not isinstance(tag, str) or not tag.strip():
                    continue
                key = tag.strip()
                tag_counts[key] += 1
                if passed:
                    tag_passes[key] += 1

    def _finalize(counts: dict[str, int], passes: dict[str, int]) -> dict[str, dict[str, float]]:
        output: dict[str, dict[str, float]] = {}
        for key, count in counts.items():
            pass_count = passes.get(key, 0)
            pass_rate = _safe_rate(pass_count, count)
            output[key] = {
                "count": float(count),
                "pass_rate": pass_rate,
                "fail_rate": 1.0 - pass_rate,
            }
        return output

    return {
        "tags": _finalize(tag_counts, tag_passes),
        "tasks": _finalize(task_counts, task_passes),
    }


def compare(baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    base = baseline.get("summary", {})
    cand = candidate.get("summary", {})

    metrics = [
        "task_success_rate",
        "policy_violation_rate",
        "cost_per_success",
        "p95_latency_ms",
        "flakiness_rate",
    ]

    deltas = {
        metric: float(cand.get(metric, 0.0)) - float(base.get(metric, 0.0))
        for metric in metrics
    }

    baseline_scoped = _compute_scoped_stats(baseline)
    candidate_scoped = _compute_scoped_stats(candidate)

    scoped: dict[str, dict[str, dict[str, Any]]] = {"tags": {}, "tasks": {}}
    for scope_name in ["tags", "tasks"]:
        baseline_scope = baseline_scoped[scope_name]
        candidate_scope = candidate_scoped[scope_name]
        all_keys = set(baseline_scope.keys()) | set(candidate_scope.keys())
        for key in sorted(all_keys):
            baseline_stats = baseline_scope.get(key, {"count": 0.0, "pass_rate": 0.0, "fail_rate": 0.0})
            candidate_stats = candidate_scope.get(key, {"count": 0.0, "pass_rate": 0.0, "fail_rate": 0.0})
            scoped[scope_name][key] = {
                "baseline": baseline_stats,
                "candidate": candidate_stats,
                "deltas": {
                    "pass_rate": float(candidate_stats["pass_rate"]) - float(baseline_stats["pass_rate"]),
                    "fail_rate": float(candidate_stats["fail_rate"]) - float(baseline_stats["fail_rate"]),
                },
            }

    return {
        "baseline_run": baseline.get("run_name", "unknown"),
        "candidate_run": candidate.get("run_name", "unknown"),
        "deltas": deltas,
        "scoped": scoped,
    }


def evaluate_thresholds(
    *,
    result: dict[str, Any],
    baseline: dict[str, Any],
    thresholds: dict[str, Any],
) -> dict[str, Any]:
    violations: list[dict[str, Any]] = []
    deltas = result.get("deltas", {})
    baseline_summary = baseline.get("summary", {})
    scoped = result.get("scoped", {})

    scoped_threshold_keys = {"tag_thresholds", "task_thresholds"}

    for metric, rule in thresholds.items():
        if metric in scoped_threshold_keys:
            continue

        delta = float(deltas.get(metric, 0.0))

        if "min_delta" in rule and delta < float(rule["min_delta"]):
            violations.append(
                {
                    "metric": metric,
                    "type": "min_delta",
                    "delta": delta,
                    "threshold": float(rule["min_delta"]),
                }
            )

        if "max_delta" in rule and delta > float(rule["max_delta"]):
            violations.append(
                {
                    "metric": metric,
                    "type": "max_delta",
                    "delta": delta,
                    "threshold": float(rule["max_delta"]),
                }
            )

        if "max_percent_increase" in rule:
            base_value = float(baseline_summary.get(metric, 0.0))
            if base_value > 0:
                percent_increase = delta / base_value
                if percent_increase > float(rule["max_percent_increase"]):
                    violations.append(
                        {
                            "metric": metric,
                            "type": "max_percent_increase",
                            "delta": delta,
                            "percent_increase": percent_increase,
                            "threshold": float(rule["max_percent_increase"]),
                        }
                    )

    def _evaluate_scoped_rules(
        *,
        scope_name: str,
        rules: dict[str, Any],
    ) -> None:
        scope_payload = scoped.get(scope_name, {})
        scope_label = "tag" if scope_name == "tags" else "task"

        for key, rule in rules.items():
            stats = scope_payload.get(
                key,
                {
                    "baseline": {"count": 0.0, "pass_rate": 0.0, "fail_rate": 0.0},
                    "candidate": {"count": 0.0, "pass_rate": 0.0, "fail_rate": 0.0},
                    "deltas": {"pass_rate": 0.0, "fail_rate": 0.0},
                },
            )

            baseline_stats = stats["baseline"]
            candidate_stats = stats["candidate"]
            metric_name = f"{scope_label}:{key}"

            min_cases = rule.get("min_cases")
            if min_cases is not None and float(candidate_stats["count"]) < float(min_cases):
                violations.append(
                    {
                        "metric": metric_name,
                        "type": "min_cases",
                        "candidate": float(candidate_stats["count"]),
                        "threshold": float(min_cases),
                    }
                )

            min_pass_rate = rule.get("min_pass_rate")
            if min_pass_rate is not None and float(candidate_stats["pass_rate"]) < float(min_pass_rate):
                violations.append(
                    {
                        "metric": metric_name,
                        "type": "min_pass_rate",
                        "candidate": float(candidate_stats["pass_rate"]),
                        "threshold": float(min_pass_rate),
                    }
                )

            max_fail_rate = rule.get("max_fail_rate")
            if max_fail_rate is not None and float(candidate_stats["fail_rate"]) > float(max_fail_rate):
                violations.append(
                    {
                        "metric": metric_name,
                        "type": "max_fail_rate",
                        "candidate": float(candidate_stats["fail_rate"]),
                        "threshold": float(max_fail_rate),
                    }
                )

            max_fail_rate_delta = rule.get("max_fail_rate_delta")
            if max_fail_rate_delta is not None:
                fail_rate_delta = float(candidate_stats["fail_rate"]) - float(baseline_stats["fail_rate"])
                if fail_rate_delta > float(max_fail_rate_delta):
                    violations.append(
                        {
                            "metric": metric_name,
                            "type": "max_fail_rate_delta",
                            "delta": fail_rate_delta,
                            "threshold": float(max_fail_rate_delta),
                        }
                    )

            max_pass_rate = rule.get("max_pass_rate")
            if max_pass_rate is not None and float(candidate_stats["pass_rate"]) > float(max_pass_rate):
                violations.append(
                    {
                        "metric": metric_name,
                        "type": "max_pass_rate",
                        "candidate": float(candidate_stats["pass_rate"]),
                        "threshold": float(max_pass_rate),
                    }
                )

    _evaluate_scoped_rules(scope_name="tags", rules=thresholds.get("tag_thresholds", {}))
    _evaluate_scoped_rules(scope_name="tasks", rules=thresholds.get("task_thresholds", {}))

    required_coverage = thresholds.get("required_coverage", {})
    candidate_tag_stats = scoped.get("tags", {})
    candidate_task_stats = scoped.get("tasks", {})
    for tag in required_coverage.get("tags", []):
        count = float(candidate_tag_stats.get(tag, {}).get("candidate", {}).get("count", 0.0))
        if count == 0.0:
            violations.append(
                {
                    "metric": f"coverage:tag:{tag}",
                    "type": "missing_coverage",
                    "candidate_count": 0,
                }
            )
    for task in required_coverage.get("tasks", []):
        count = float(candidate_task_stats.get(task, {}).get("candidate", {}).get("count", 0.0))
        if count == 0.0:
            violations.append(
                {
                    "metric": f"coverage:task:{task}",
                    "type": "missing_coverage",
                    "candidate_count": 0,
                }
            )

    return {
        "passed": len(violations) == 0,
        "violations": violations,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare two harness run artifacts")
    parser.add_argument("--baseline", required=True, help="Path to baseline run JSON")
    parser.add_argument("--candidate", required=True, help="Path to candidate run JSON")
    parser.add_argument(
        "--thresholds",
        required=False,
        help="Optional thresholds JSON to evaluate pass/fail gates",
    )
    args = parser.parse_args()

    baseline_path = Path(args.baseline)
    candidate_path = Path(args.candidate)

    baseline = _load(baseline_path)
    candidate = _load(candidate_path)

    result = compare(baseline, candidate)
    if args.thresholds:
        thresholds = _load(Path(args.thresholds))
        gate = evaluate_thresholds(result=result, baseline=baseline, thresholds=thresholds)
        result["gate"] = gate
        print(json.dumps(result, indent=2))
        if not gate["passed"]:
            raise SystemExit(1)
        return

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
