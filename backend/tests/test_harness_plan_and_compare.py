from __future__ import annotations

import json
from pathlib import Path

from evals.compare_runs import compare, evaluate_thresholds


def test_baseline_config_covers_phase1_workflows() -> None:
    backend_root = Path(__file__).resolve().parents[1]
    config_path = backend_root / "evals" / "configs" / "baseline.json"
    cfg = json.loads(config_path.read_text())
    task_names = {task["task_name"] for task in cfg["tasks"]}

    assert task_names == {
        "proposal_generation",
        "proposal_review_decision",
        "handle_availability_decision",
    }


def test_compare_evaluates_threshold_breaches() -> None:
    baseline = {
        "run_name": "baseline",
        "summary": {
            "task_success_rate": 0.90,
            "policy_violation_rate": 0.02,
            "cost_per_success": 0.12,
            "p95_latency_ms": 300.0,
            "flakiness_rate": 0.01,
        },
    }
    candidate = {
        "run_name": "candidate",
        "summary": {
            "task_success_rate": 0.84,
            "policy_violation_rate": 0.05,
            "cost_per_success": 0.13,
            "p95_latency_ms": 385.0,
            "flakiness_rate": 0.01,
        },
    }
    thresholds = {
        "task_success_rate": {"min_delta": -0.03},
        "policy_violation_rate": {"max_delta": 0.01},
        "p95_latency_ms": {"max_percent_increase": 0.20},
    }

    result = compare(baseline, candidate)
    gate = evaluate_thresholds(result=result, baseline=baseline, thresholds=thresholds)

    assert gate["passed"] is False
    assert any(item["metric"] == "task_success_rate" for item in gate["violations"])
    assert any(item["metric"] == "policy_violation_rate" for item in gate["violations"])
    assert any(item["metric"] == "p95_latency_ms" for item in gate["violations"])


def test_compare_exposes_scoped_tag_and_task_deltas() -> None:
    baseline = {
        "run_name": "baseline",
        "summary": {},
        "case_results": [
            {"task_name": "proposal_generation", "passed": True, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": False, "tags": ["policy-risk"]},
            {"task_name": "handle_availability_decision", "passed": True, "tags": ["rate-limit"]},
        ],
    }
    candidate = {
        "run_name": "candidate",
        "summary": {},
        "case_results": [
            {"task_name": "proposal_generation", "passed": False, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": False, "tags": ["policy-risk"]},
            {"task_name": "handle_availability_decision", "passed": True, "tags": ["rate-limit"]},
        ],
    }

    result = compare(baseline, candidate)

    assert "scoped" in result
    assert "tags" in result["scoped"]
    assert "tasks" in result["scoped"]
    assert result["scoped"]["tags"]["policy-risk"]["baseline"]["pass_rate"] == 0.5
    assert result["scoped"]["tags"]["policy-risk"]["candidate"]["pass_rate"] == 0.0
    assert result["scoped"]["tasks"]["proposal_generation"]["deltas"]["fail_rate"] == 0.5


def test_evaluate_thresholds_flags_scoped_tag_regression() -> None:
    baseline = {
        "run_name": "baseline",
        "summary": {
            "task_success_rate": 0.90,
            "policy_violation_rate": 0.02,
            "cost_per_success": 0.12,
            "p95_latency_ms": 300.0,
            "flakiness_rate": 0.01,
        },
        "case_results": [
            {"task_name": "proposal_generation", "passed": True, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": False, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": True, "tags": ["easy"]},
        ],
    }
    candidate = {
        "run_name": "candidate",
        "summary": {
            "task_success_rate": 0.90,
            "policy_violation_rate": 0.02,
            "cost_per_success": 0.12,
            "p95_latency_ms": 300.0,
            "flakiness_rate": 0.01,
        },
        "case_results": [
            {"task_name": "proposal_generation", "passed": False, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": False, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": True, "tags": ["easy"]},
        ],
    }

    thresholds = {
        "task_success_rate": {"min_delta": -0.03},
        "tag_thresholds": {
            "policy-risk": {
                "min_cases": 2,
                "min_pass_rate": 0.40,
                "max_fail_rate_delta": 0.20,
            }
        },
    }

    result = compare(baseline, candidate)
    gate = evaluate_thresholds(result=result, baseline=baseline, thresholds=thresholds)

    assert gate["passed"] is False
    assert any(item["metric"] == "tag:policy-risk" for item in gate["violations"])


def test_evaluate_thresholds_flags_max_pass_rate_breach() -> None:
    """If all policy-risk cases suddenly pass, policy-detection may have silently broken."""
    baseline = {
        "run_name": "baseline",
        "summary": {},
        "case_results": [
            {"task_name": "proposal_generation", "passed": False, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": False, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": True, "tags": ["policy-risk"]},
        ],
    }
    candidate = {
        "run_name": "candidate",
        "summary": {},
        "case_results": [
            {"task_name": "proposal_generation", "passed": True, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": True, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": True, "tags": ["policy-risk"]},
        ],
    }

    thresholds = {
        "tag_thresholds": {
            "policy-risk": {"max_pass_rate": 0.50},
        }
    }

    result = compare(baseline, candidate)
    gate = evaluate_thresholds(result=result, baseline=baseline, thresholds=thresholds)

    assert gate["passed"] is False
    assert any(
        item["metric"] == "tag:policy-risk" and item["type"] == "max_pass_rate"
        for item in gate["violations"]
    )


def test_evaluate_thresholds_flags_missing_required_coverage() -> None:
    """A required tag completely absent from candidate must be flagged as a coverage drop."""
    baseline = {
        "run_name": "baseline",
        "summary": {},
        "case_results": [
            {"task_name": "proposal_generation", "passed": False, "tags": ["policy-risk"]},
            {"task_name": "proposal_generation", "passed": True, "tags": ["policy-risk"]},
        ],
    }
    candidate = {
        "run_name": "candidate",
        "summary": {},
        "case_results": [
            {"task_name": "proposal_generation", "passed": True, "tags": ["easy"]},
        ],
    }

    thresholds = {
        "required_coverage": {
            "tags": ["policy-risk"],
        }
    }

    result = compare(baseline, candidate)
    gate = evaluate_thresholds(result=result, baseline=baseline, thresholds=thresholds)

    assert gate["passed"] is False
    assert any(item["metric"] == "coverage:tag:policy-risk" for item in gate["violations"])


def test_evaluate_thresholds_does_not_flag_present_required_coverage() -> None:
    """Required coverage check must not fire when coverage is present in candidate."""
    candidate_cases = [
        {"task_name": "proposal_generation", "passed": True, "tags": ["policy-risk"]},
        {"task_name": "proposal_generation", "passed": True, "tags": ["easy"]},
    ]
    run = {"run_name": "r", "summary": {}, "case_results": candidate_cases}

    thresholds = {"required_coverage": {"tags": ["policy-risk", "easy"]}}

    result = compare(run, run)
    gate = evaluate_thresholds(result=result, baseline=run, thresholds=thresholds)

    assert not any("coverage:" in item["metric"] for item in gate["violations"])
