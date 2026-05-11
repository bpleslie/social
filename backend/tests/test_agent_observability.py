from __future__ import annotations

from app.db.repositories import AgentObservabilityRepository


def test_observability_repository_persists_trace_shadow_and_failure(tmp_path) -> None:
    db_path = tmp_path / "observability.db"
    repo = AgentObservabilityRepository(database_url=f"sqlite+pysqlite:///{db_path}")
    repo.create_tables()

    trace = repo.log_trace_event(
        trace_id="tr_1",
        workspace_id="ws_1",
        task_name="proposal_generation",
        event_type="tool_call",
        payload={"tool": "replicate", "retry": 1},
    )
    assert trace["trace_id"] == "tr_1"
    assert trace["event_type"] == "tool_call"

    shadow = repo.enqueue_shadow_eval(
        workspace_id="ws_1",
        task_name="proposal_generation",
        trace_id="tr_1",
        route_variant="control",
        input_payload={"proposal_id": "ap_1"},
        output_payload={"suggested_handle": "@good.handle", "reasons": ["clear fit"]},
        expected_payload={"must_include_fields": ["suggested_handle", "reasons"], "banned_terms": []},
        tags=["shadow", "control"],
        retries=1,
        tool_calls=1,
        latency_ms=220.0,
        cost_usd=0.01,
    )
    assert shadow["task_name"] == "proposal_generation"
    assert shadow["status"] == "pending"

    pending = repo.list_shadow_eval_records(limit=10)
    assert len(pending) == 1
    assert pending[0]["trace_id"] == "tr_1"

    failure = repo.enqueue_failure_case(
        source="shadow_eval",
        task_name="proposal_generation",
        trace_id="tr_1",
        failure_type="policy_violation",
        payload={"reason": "banned_terms:get rich quick"},
    )
    assert failure["status"] == "open"

    open_failures = repo.list_failure_cases(limit=10)
    assert len(open_failures) == 1
    assert open_failures[0]["failure_type"] == "policy_violation"
