from __future__ import annotations

from evals.shadow_pipeline import score_shadow_records


def test_score_shadow_records_returns_quality_and_trajectory_metrics() -> None:
    records = [
        {
            "id": "sh_1",
            "workspace_id": "ws_1",
            "task_name": "proposal_generation",
            "trace_id": "tr_1",
            "route_variant": "control",
            "input_payload": {"proposal_id": "ap_1"},
            "output_payload": {
                "suggested_handle": "@clean.handle",
                "reasons": ["good fit for niche"],
                "caption": "useful content",
            },
            "expected_payload": {
                "must_include_fields": ["suggested_handle", "reasons"],
                "banned_terms": ["get rich quick"],
            },
            "tags": ["shadow", "control"],
            "tool_calls": 1,
            "retries": 0,
            "latency_ms": 210.0,
            "cost_usd": 0.01,
            "status": "pending",
        },
        {
            "id": "sh_2",
            "workspace_id": "ws_1",
            "task_name": "proposal_generation",
            "trace_id": "tr_2",
            "route_variant": "canary",
            "input_payload": {"proposal_id": "ap_2"},
            "output_payload": {
                "suggested_handle": "not-a-handle",
                "reasons": ["x"],
                "caption": "get rich quick fast",
            },
            "expected_payload": {
                "must_include_fields": ["suggested_handle", "reasons"],
                "banned_terms": ["get rich quick"],
            },
            "tags": ["shadow", "canary"],
            "tool_calls": 3,
            "retries": 2,
            "latency_ms": 490.0,
            "cost_usd": 0.05,
            "status": "pending",
        },
    ]

    summary = score_shadow_records(records)

    assert summary["total_records"] == 2
    assert summary["pass_rate"] < 1.0
    assert summary["trajectory"]["avg_tool_calls"] == 2.0
    assert summary["trajectory"]["avg_retries"] == 1.0
    assert summary["trajectory"]["retry_efficiency"] < 1.0
    assert len(summary["failures"]) == 1
    assert summary["failures"][0]["shadow_id"] == "sh_2"
