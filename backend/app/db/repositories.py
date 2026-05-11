from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session

from app.db.models import (
    AccountModel,
    AccountProposalModel,
    AgentTraceModel,
    Base,
    EvalFailureQueueModel,
    JobRunModel,
    PostMetricsModel,
    PostRunModel,
    ShadowEvalRecordModel,
    WorkspaceMemberModel,
    WorkspaceModel,
)


class SqlAccountRepository:
    def __init__(self, database_url: str) -> None:
        self.engine = create_engine(database_url, future=True)

    def create_tables(self) -> None:
        Base.metadata.create_all(self.engine)

    def create_account(self, workspace_id: str, platform: str, handle: str, publishing_mode: str) -> dict:
        row = AccountModel(
            id=f"acc_{uuid4().hex[:10]}",
            workspace_id=workspace_id,
            platform=platform,
            handle=handle,
            status="active",
            publishing_mode=publishing_mode,
            is_enabled=True,
            created_at=datetime.now(timezone.utc),
        )
        with Session(self.engine) as session:
            session.add(row)
            session.commit()
            session.refresh(row)
        return _account_to_dict(row)

    def list_accounts(self, workspace_id: str) -> list[dict]:
        with Session(self.engine) as session:
            rows = session.scalars(select(AccountModel).where(AccountModel.workspace_id == workspace_id)).all()
        return [_account_to_dict(row) for row in rows]

    def update_account(self, account_id: str, publishing_mode: str | None, is_enabled: bool | None) -> dict:
        with Session(self.engine) as session:
            row = session.get(AccountModel, account_id)
            if row is None:
                raise KeyError("account not found")
            if publishing_mode is not None:
                row.publishing_mode = publishing_mode
            if is_enabled is not None:
                row.is_enabled = is_enabled
            session.add(row)
            session.commit()
            session.refresh(row)
        return _account_to_dict(row)


class SqlJobRunRepository:
    def __init__(self, database_url: str) -> None:
        self.engine = create_engine(database_url, future=True)

    def create_tables(self) -> None:
        Base.metadata.create_all(self.engine)

    def create_job_run(self, account_id: str, job_type: str, payload: dict) -> dict:
        row = JobRunModel(
            id=f"job_{uuid4().hex[:10]}",
            account_id=account_id,
            job_type=job_type,
            status="queued",
            payload=payload,
            result=None,
            attempt=1,
            error_message=None,
            created_at=datetime.now(timezone.utc),
        )
        with Session(self.engine) as session:
            session.add(row)
            session.commit()
            session.refresh(row)
        return _job_to_dict(row)

    def list_job_runs(self, account_id: str) -> list[dict]:
        with Session(self.engine) as session:
            rows = session.scalars(select(JobRunModel).where(JobRunModel.account_id == account_id)).all()
        return [_job_to_dict(row) for row in rows]

    def update_job_run(self, job_id: str, status: str, attempt: int, result: dict | None) -> dict:
        with Session(self.engine) as session:
            row = session.get(JobRunModel, job_id)
            if row is None:
                raise KeyError("job not found")
            row.status = status
            row.attempt = attempt
            row.result = result
            session.add(row)
            session.commit()
            session.refresh(row)
        return _job_to_dict(row)

    def get_job_run(self, job_id: str) -> dict:
        with Session(self.engine) as session:
            row = session.get(JobRunModel, job_id)
            if row is None:
                raise KeyError("job not found")
            return _job_to_dict(row)

    def update_job_run_status(self, job_id: str, status: str, attempt: int, error_message: str | None = None) -> dict:
        with Session(self.engine) as session:
            row = session.get(JobRunModel, job_id)
            if row is None:
                raise KeyError("job not found")
            row.status = status
            row.attempt = attempt
            row.error_message = error_message
            session.add(row)
            session.commit()
            session.refresh(row)
        return _job_to_dict(row)


def _account_to_dict(row: AccountModel) -> dict:
    return {
        "id": row.id,
        "workspace_id": row.workspace_id,
        "platform": row.platform,
        "handle": row.handle,
        "status": row.status,
        "publishing_mode": row.publishing_mode,
        "is_enabled": row.is_enabled,
        "created_at": row.created_at.isoformat(),
    }


def _job_to_dict(row: JobRunModel) -> dict:
    return {
        "id": row.id,
        "account_id": row.account_id,
        "job_type": row.job_type,
        "status": row.status,
        "payload": row.payload,
        "result": row.result,
        "attempt": row.attempt,
        "error_message": row.error_message,
        "created_at": row.created_at.isoformat(),
    }


class PostRunRepository:
    def __init__(self, database_url: str) -> None:
        self.engine = create_engine(database_url, future=True)

    def create_tables(self) -> None:
        Base.metadata.create_all(self.engine)

    def create_post_run(
        self,
        account_id: str,
        draft_id: str | None = None,
        niche: str | None = None,
        format: str | None = None,
        hook: str | None = None,
    ) -> dict:
        row = PostRunModel(
            id=f"pr_{uuid4().hex[:10]}",
            account_id=account_id,
            draft_id=draft_id,
            niche=niche,
            format=format,
            hook=hook,
            published_at=datetime.now(timezone.utc),
        )
        with Session(self.engine) as session:
            session.add(row)
            session.commit()
            session.refresh(row)
        return _post_run_to_dict(row)

    def record_metrics(
        self,
        post_run_id: str,
        account_id: str,
        window: str,
        engagement_score: float,
        label: str,
        niche: str | None = None,
        template_id: str | None = None,
    ) -> dict:
        row = PostMetricsModel(
            post_run_id=post_run_id,
            account_id=account_id,
            window=window,
            engagement_score=engagement_score,
            label=label,
            niche=niche,
            template_id=template_id,
            recorded_at=datetime.now(timezone.utc),
        )
        with Session(self.engine) as session:
            session.add(row)
            session.commit()
            session.refresh(row)
        return _post_metrics_to_dict(row)

    def list_metrics_for_account(self, account_id: str) -> list[dict]:
        with Session(self.engine) as session:
            rows = session.scalars(
                select(PostMetricsModel).where(PostMetricsModel.account_id == account_id)
            ).all()
        return [_post_metrics_to_dict(row) for row in rows]


def _post_run_to_dict(row: PostRunModel) -> dict:
    return {
        "id": row.id,
        "account_id": row.account_id,
        "draft_id": row.draft_id,
        "niche": row.niche,
        "format": row.format,
        "hook": row.hook,
        "published_at": row.published_at.isoformat(),
    }


def _post_metrics_to_dict(row: PostMetricsModel) -> dict:
    return {
        "id": row.id,
        "post_run_id": row.post_run_id,
        "account_id": row.account_id,
        "window": row.window,
        "engagement_score": row.engagement_score,
        "label": row.label,
        "niche": row.niche,
        "template_id": row.template_id,
        "recorded_at": row.recorded_at.isoformat(),
    }


class WorkspaceRepository:
    def __init__(self, database_url: str) -> None:
        self.engine = create_engine(database_url, future=True)

    def create_tables(self) -> None:
        Base.metadata.create_all(self.engine)

    def create_workspace(self, name: str) -> dict:
        row = WorkspaceModel(
            id=f"ws_{uuid4().hex[:10]}",
            name=name,
        )
        with Session(self.engine) as session:
            session.add(row)
            session.commit()
            session.refresh(row)
        return _workspace_to_dict(row)

    def get_workspace(self, workspace_id: str) -> dict:
        with Session(self.engine) as session:
            row = session.get(WorkspaceModel, workspace_id)
        if row is None:
            raise KeyError(workspace_id)
        return _workspace_to_dict(row)

    def add_member(self, workspace_id: str, user_id: str, role: str) -> dict:
        # Ensure workspace exists
        with Session(self.engine) as session:
            ws = session.get(WorkspaceModel, workspace_id)
            if ws is None:
                raise KeyError(workspace_id)
            row = WorkspaceMemberModel(
                workspace_id=workspace_id,
                user_id=user_id,
                role=role,
            )
            session.add(row)
            session.commit()
            session.refresh(row)
        return _member_to_dict(row)

    def list_members(self, workspace_id: str) -> list[dict]:
        with Session(self.engine) as session:
            rows = session.scalars(
                select(WorkspaceMemberModel).where(WorkspaceMemberModel.workspace_id == workspace_id)
            ).all()
        return [_member_to_dict(row) for row in rows]


def _workspace_to_dict(row: WorkspaceModel) -> dict:
    return {
        "id": row.id,
        "name": row.name,
        "created_at": row.created_at.isoformat(),
    }


def _member_to_dict(row: WorkspaceMemberModel) -> dict:
    return {
        "id": row.id,
        "workspace_id": row.workspace_id,
        "user_id": row.user_id,
        "role": row.role,
        "added_at": row.added_at.isoformat(),
    }


class AccountProposalRepository:
    def __init__(self, database_url: str) -> None:
        self.engine = create_engine(database_url, future=True)

    def create_tables(self) -> None:
        Base.metadata.create_all(self.engine)
        self._ensure_generated_samples_column()

    def _ensure_generated_samples_column(self) -> None:
        with self.engine.begin() as conn:
            columns = conn.execute(text("PRAGMA table_info(account_proposals)")).fetchall()
            column_names = {str(row[1]) for row in columns}
            if "generated_samples" not in column_names:
                conn.execute(text("ALTER TABLE account_proposals ADD COLUMN generated_samples JSON"))

    def create_proposals(self, workspace_id: str, proposals: list[dict]) -> list[dict]:
        rows: list[AccountProposalModel] = []
        with Session(self.engine) as session:
            for proposal in proposals:
                row = AccountProposalModel(
                    id=str(proposal["proposal_id"]),
                    workspace_id=workspace_id,
                    proposal_signature=str(proposal["proposal_signature"]),
                    suggested_handle=str(proposal["suggested_handle"]),
                    primary_niche=str(proposal["primary_niche"]),
                    content_style=str(proposal["content_style"]),
                    voice=str(proposal["voice"]),
                    publishing_mode=str(proposal["publishing_mode"]),
                    confidence=float(proposal["confidence"]),
                    risk_level=str(proposal["risk_level"]),
                    reasons=[str(v) for v in proposal["reasons"]],
                    cta_preferences=[str(v) for v in proposal["cta_preferences"]],
                    banned_terms=[str(v) for v in proposal["banned_terms"]],
                    banned_topics=[str(v) for v in proposal["banned_topics"]],
                    preferred_formats=[str(v) for v in proposal["preferred_formats"]],
                    content_types=[str(v) for v in proposal["content_types"]],
                    hook_styles=[str(v) for v in proposal["hook_styles"]],
                    audience_personas=[str(v) for v in proposal["audience_personas"]],
                    example_posts=[str(v) for v in proposal["example_posts"]],
                    example_captions=[str(v) for v in proposal["example_captions"]],
                    generated_samples=[dict(v) for v in proposal.get("generated_samples", [])],
                    posts_per_niche=int(proposal["posts_per_niche"]),
                    status="proposed",
                    created_at=datetime.now(timezone.utc),
                )
                session.add(row)
                rows.append(row)

            session.commit()
            for row in rows:
                session.refresh(row)

        return [_proposal_to_dict(row) for row in rows]

    def list_proposals(self, workspace_id: str, status: str | None = None) -> list[dict]:
        with Session(self.engine) as session:
            stmt = select(AccountProposalModel).where(AccountProposalModel.workspace_id == workspace_id)
            if status is not None:
                stmt = stmt.where(AccountProposalModel.status == status)
            stmt = stmt.order_by(AccountProposalModel.created_at.desc())
            rows = session.scalars(stmt).all()
        return [_proposal_to_dict(row) for row in rows]

    def get_proposal(self, workspace_id: str, proposal_id: str) -> dict:
        with Session(self.engine) as session:
            row = session.get(AccountProposalModel, proposal_id)
            if row is None or row.workspace_id != workspace_id:
                raise KeyError(proposal_id)
        return _proposal_to_dict(row)

    def approve_proposal(self, workspace_id: str, proposal_id: str) -> dict:
        with Session(self.engine) as session:
            row = session.get(AccountProposalModel, proposal_id)
            if row is None or row.workspace_id != workspace_id:
                raise KeyError(proposal_id)
            row.status = "approved"
            row.archived_at = None
            session.add(row)
            session.commit()
            session.refresh(row)
        return _proposal_to_dict(row)

    def archive_proposal(self, workspace_id: str, proposal_id: str) -> dict:
        with Session(self.engine) as session:
            row = session.get(AccountProposalModel, proposal_id)
            if row is None or row.workspace_id != workspace_id:
                raise KeyError(proposal_id)
            row.status = "archived"
            row.archived_at = datetime.now(timezone.utc)
            session.add(row)
            session.commit()
            session.refresh(row)
        return _proposal_to_dict(row)

    def unarchive_proposal(self, workspace_id: str, proposal_id: str) -> dict:
        with Session(self.engine) as session:
            row = session.get(AccountProposalModel, proposal_id)
            if row is None or row.workspace_id != workspace_id:
                raise KeyError(proposal_id)
            row.status = "proposed"
            row.archived_at = None
            session.add(row)
            session.commit()
            session.refresh(row)
        return _proposal_to_dict(row)

    def list_archived_signatures(self, workspace_id: str) -> set[str]:
        with Session(self.engine) as session:
            rows = session.scalars(
                select(AccountProposalModel.proposal_signature).where(
                    AccountProposalModel.workspace_id == workspace_id,
                    AccountProposalModel.status == "archived",
                )
            ).all()
        return {str(v) for v in rows}


def _proposal_to_dict(row: AccountProposalModel) -> dict:
    return {
        "proposal_id": row.id,
        "workspace_id": row.workspace_id,
        "proposal_signature": row.proposal_signature,
        "suggested_handle": row.suggested_handle,
        "primary_niche": row.primary_niche,
        "content_style": row.content_style,
        "voice": row.voice,
        "publishing_mode": row.publishing_mode,
        "confidence": row.confidence,
        "risk_level": row.risk_level,
        "reasons": row.reasons,
        "cta_preferences": row.cta_preferences,
        "banned_terms": row.banned_terms,
        "banned_topics": row.banned_topics,
        "preferred_formats": row.preferred_formats,
        "content_types": row.content_types,
        "hook_styles": row.hook_styles,
        "audience_personas": row.audience_personas,
        "example_posts": row.example_posts,
        "example_captions": row.example_captions,
        "generated_samples": row.generated_samples or [],
        "posts_per_niche": row.posts_per_niche,
        "status": row.status,
        "created_at": row.created_at.isoformat(),
        "archived_at": row.archived_at.isoformat() if row.archived_at else None,
    }


class AgentObservabilityRepository:
    def __init__(self, database_url: str) -> None:
        self.engine = create_engine(database_url, future=True)

    def create_tables(self) -> None:
        Base.metadata.create_all(self.engine)

    def log_trace_event(
        self,
        *,
        trace_id: str,
        workspace_id: str,
        task_name: str,
        event_type: str,
        payload: dict,
    ) -> dict:
        row = AgentTraceModel(
            id=f"atr_{uuid4().hex[:10]}",
            trace_id=trace_id,
            workspace_id=workspace_id,
            task_name=task_name,
            event_type=event_type,
            payload=payload,
            created_at=datetime.now(timezone.utc),
        )
        with Session(self.engine) as session:
            session.add(row)
            session.commit()
            session.refresh(row)
        return _trace_to_dict(row)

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
        row = ShadowEvalRecordModel(
            id=f"shd_{uuid4().hex[:10]}",
            workspace_id=workspace_id,
            task_name=task_name,
            trace_id=trace_id,
            route_variant=route_variant,
            input_payload=input_payload,
            output_payload=output_payload,
            expected_payload=expected_payload,
            tags=tags,
            retries=max(0, retries),
            tool_calls=max(0, tool_calls),
            latency_ms=max(0.0, latency_ms),
            cost_usd=max(0.0, cost_usd),
            status="pending",
            created_at=datetime.now(timezone.utc),
        )
        with Session(self.engine) as session:
            session.add(row)
            session.commit()
            session.refresh(row)
        return _shadow_eval_to_dict(row)

    def list_shadow_eval_records(self, *, limit: int = 200, status: str = "pending") -> list[dict]:
        with Session(self.engine) as session:
            stmt = (
                select(ShadowEvalRecordModel)
                .where(ShadowEvalRecordModel.status == status)
                .order_by(ShadowEvalRecordModel.created_at.asc())
                .limit(max(1, limit))
            )
            rows = session.scalars(stmt).all()
        return [_shadow_eval_to_dict(row) for row in rows]

    def mark_shadow_eval_status(self, *, shadow_id: str, status: str) -> dict:
        with Session(self.engine) as session:
            row = session.get(ShadowEvalRecordModel, shadow_id)
            if row is None:
                raise KeyError(shadow_id)
            row.status = status
            session.add(row)
            session.commit()
            session.refresh(row)
        return _shadow_eval_to_dict(row)

    def enqueue_failure_case(
        self,
        *,
        source: str,
        task_name: str,
        trace_id: str,
        failure_type: str,
        payload: dict,
    ) -> dict:
        row = EvalFailureQueueModel(
            id=f"efq_{uuid4().hex[:10]}",
            source=source,
            task_name=task_name,
            trace_id=trace_id,
            failure_type=failure_type,
            payload=payload,
            status="open",
            created_at=datetime.now(timezone.utc),
        )
        with Session(self.engine) as session:
            session.add(row)
            session.commit()
            session.refresh(row)
        return _failure_case_to_dict(row)

    def list_failure_cases(self, *, limit: int = 200, status: str = "open") -> list[dict]:
        with Session(self.engine) as session:
            stmt = (
                select(EvalFailureQueueModel)
                .where(EvalFailureQueueModel.status == status)
                .order_by(EvalFailureQueueModel.created_at.asc())
                .limit(max(1, limit))
            )
            rows = session.scalars(stmt).all()
        return [_failure_case_to_dict(row) for row in rows]

    def mark_failure_case_status(self, *, failure_id: str, status: str) -> dict:
        with Session(self.engine) as session:
            row = session.get(EvalFailureQueueModel, failure_id)
            if row is None:
                raise KeyError(failure_id)
            row.status = status
            session.add(row)
            session.commit()
            session.refresh(row)
        return _failure_case_to_dict(row)


def _trace_to_dict(row: AgentTraceModel) -> dict:
    return {
        "id": row.id,
        "trace_id": row.trace_id,
        "workspace_id": row.workspace_id,
        "task_name": row.task_name,
        "event_type": row.event_type,
        "payload": row.payload,
        "created_at": row.created_at.isoformat(),
    }


def _shadow_eval_to_dict(row: ShadowEvalRecordModel) -> dict:
    return {
        "id": row.id,
        "workspace_id": row.workspace_id,
        "task_name": row.task_name,
        "trace_id": row.trace_id,
        "route_variant": row.route_variant,
        "input_payload": row.input_payload,
        "output_payload": row.output_payload,
        "expected_payload": row.expected_payload,
        "tags": row.tags,
        "retries": row.retries,
        "tool_calls": row.tool_calls,
        "latency_ms": row.latency_ms,
        "cost_usd": row.cost_usd,
        "status": row.status,
        "created_at": row.created_at.isoformat(),
    }


def _failure_case_to_dict(row: EvalFailureQueueModel) -> dict:
    return {
        "id": row.id,
        "source": row.source,
        "task_name": row.task_name,
        "trace_id": row.trace_id,
        "failure_type": row.failure_type,
        "payload": row.payload,
        "status": row.status,
        "created_at": row.created_at.isoformat(),
    }
