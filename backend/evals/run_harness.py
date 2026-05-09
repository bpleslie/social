from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import random
from typing import Any

from evals.scorers import SCORER_REGISTRY


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        rows.append(json.loads(line))
    return rows


def _compute_summary(case_results: list[dict[str, Any]]) -> dict[str, Any]:
    if not case_results:
        return {
            "total_cases": 0,
            "passed_cases": 0,
            "task_success_rate": 0.0,
            "policy_violation_rate": 0.0,
            "cost_per_success": 0.0,
            "p95_latency_ms": 0.0,
            "flakiness_rate": 0.0,
        }

    total = len(case_results)
    passed = sum(1 for item in case_results if item["passed"])
    policy_violations = sum(
        1
        for item in case_results
        if any("banned_terms:" in reason for reason in item["reasons"])
    )
    total_cost = sum(float(item.get("estimated_cost_usd", 0.0)) for item in case_results)
    latencies = sorted(float(item.get("latency_ms", 0.0)) for item in case_results)
    p95_index = max(0, int(len(latencies) * 0.95) - 1)
    p95_latency = latencies[p95_index]

    return {
        "total_cases": total,
        "passed_cases": passed,
        "task_success_rate": passed / total,
        "policy_violation_rate": policy_violations / total,
        "cost_per_success": (total_cost / passed) if passed else 0.0,
        "p95_latency_ms": p95_latency,
        "flakiness_rate": 0.0,
    }


def run_harness(config_path: Path) -> dict[str, Any]:
    root = Path(__file__).resolve().parents[1]
    config = _load_json(config_path)
    run_name = str(config.get("run_name", "unnamed"))
    seed = int(config.get("seed", 0))
    random.seed(seed)

    case_results: list[dict[str, Any]] = []

    for task_cfg in config.get("tasks", []):
        task_name = str(task_cfg["task_name"])
        task_spec_path = root / str(task_cfg["task_spec_path"])
        dataset_path = root / str(task_cfg["dataset_path"])
        scorer_name = str(task_cfg["scorer"])

        task_spec = _load_json(task_spec_path)
        dataset = _load_jsonl(dataset_path)
        scorer = SCORER_REGISTRY[scorer_name]

        for case in dataset:
            actual = case.get("actual", {})
            expected = case.get("expected", {})

            score = scorer(
                case_id=str(case["case_id"]),
                task_name=task_name,
                task_spec=task_spec,
                expected=expected,
                actual=actual,
            )

            # Placeholder values until live model execution and instrumentation are wired.
            score.latency_ms = float(case.get("latency_ms", random.randint(120, 480)))
            score.estimated_cost_usd = float(case.get("estimated_cost_usd", 0.0))

            case_results.append(
                {
                    "case_id": score.case_id,
                    "task_name": score.task_name,
                    "passed": score.passed,
                    "score": score.score,
                    "reasons": score.reasons,
                    "latency_ms": score.latency_ms,
                    "estimated_cost_usd": score.estimated_cost_usd,
                    "tags": case.get("tags", []),
                }
            )

    summary = _compute_summary(case_results)

    return {
        "run_name": run_name,
        "seed": seed,
        "executed_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "case_results": case_results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run AI harness evaluation suite")
    parser.add_argument("--config", required=True, help="Path to harness run config JSON")
    parser.add_argument(
        "--output",
        required=False,
        help="Optional output file path. Defaults to evals/runs/<run_name>.json",
    )
    args = parser.parse_args()

    config_path = Path(args.config)
    result = run_harness(config_path)

    default_output = Path(__file__).resolve().parent / "runs" / f"{result['run_name']}.json"
    output_path = Path(args.output) if args.output else default_output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2))

    print(f"Harness run complete: {output_path}")
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()
