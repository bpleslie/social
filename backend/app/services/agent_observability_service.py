from __future__ import annotations

import hashlib
import os
from uuid import uuid4

from app.db.repositories import AgentObservabilityRepository


class AgentObservabilityService:
    """Capture agent traces and shadow-eval records for offline quality analysis."""

    def __init__(self, repo: AgentObservabilityRepository) -> None:
        self.repo = repo

    def begin_trace(self, *, workspace_id: str, task_name: str, trace_hint: str) -> tuple[str, str]:
        trace_id = f"tr_{uuid4().hex[:10]}"
        route_variant = self._choose_route_variant(trace_hint)
        self.repo.log_trace_event(
            trace_id=trace_id,
            workspace_id=workspace_id,
            task_name=task_name,
            event_type="trace_started",
            payload={"route_variant": route_variant},
        )
        return trace_id, route_variant

    def log_event(
        self,
        *,
        trace_id: str,
        workspace_id: str,
        task_name: str,
        event_type: str,
        payload: dict,
    ) -> dict:
        return self.repo.log_trace_event(
            trace_id=trace_id,
            workspace_id=workspace_id,
            task_name=task_name,
            event_type=event_type,
            payload=payload,
        )

    def enqueue_shadow_eval(
        self,
        *,
        workspace_id: str,
        task_name: str,
        trace_id: str,
        route_variant: str,
        input_payload: dict,
        output_payload: dict,
        expected_payload: dict,
        tags: list[str],
        retries: int,
        tool_calls: int,
        latency_ms: float,
        cost_usd: float,
    ) -> dict:
        return self.repo.enqueue_shadow_eval(
            workspace_id=workspace_id,
            task_name=task_name,
            trace_id=trace_id,
            route_variant=route_variant,
            input_payload=input_payload,
            output_payload=output_payload,
            expected_payload=expected_payload,
            tags=tags,
            retries=retries,
            tool_calls=tool_calls,
            latency_ms=latency_ms,
            cost_usd=cost_usd,
        )

    @staticmethod
    def _choose_route_variant(trace_hint: str) -> str:
        percent = max(0, min(100, int(os.getenv("MODEL_CANARY_PERCENT", "0"))))
        if percent == 0:
            return "control"
        bucket = int(hashlib.sha1(trace_hint.encode("utf-8")).hexdigest()[:8], 16) % 100
        return "canary" if bucket < percent else "control"
