from __future__ import annotations

from app.db.repositories import AgentObservabilityRepository
from app.services.agent_observability_service import AgentObservabilityService


def test_choose_route_variant_respects_canary_percentage(monkeypatch, tmp_path) -> None:
    db_path = tmp_path / "observability-service.db"
    repo = AgentObservabilityRepository(database_url=f"sqlite+pysqlite:///{db_path}")
    repo.create_tables()
    service = AgentObservabilityService(repo=repo)

    monkeypatch.setenv("MODEL_CANARY_PERCENT", "100")
    trace_id, route = service.begin_trace(
        workspace_id="ws_1",
        task_name="proposal_generation",
        trace_hint="proposal-1",
    )
    assert trace_id.startswith("tr_")
    assert route == "canary"

    monkeypatch.setenv("MODEL_CANARY_PERCENT", "0")
    _, route_control = service.begin_trace(
        workspace_id="ws_1",
        task_name="proposal_generation",
        trace_hint="proposal-2",
    )
    assert route_control == "control"
