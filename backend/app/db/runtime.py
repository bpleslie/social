from __future__ import annotations

from pathlib import Path

from app.db.repositories import (
	AccountProposalRepository,
	AgentObservabilityRepository,
	PostRunRepository,
	SqlJobRunRepository,
	WorkspaceRepository,
)


DB_PATH = Path(__file__).resolve().parents[2] / "social.db"
DB_URL = f"sqlite+pysqlite:///{DB_PATH}"

job_repo = SqlJobRunRepository(database_url=DB_URL)
job_repo.create_tables()

post_run_repo = PostRunRepository(database_url=DB_URL)
post_run_repo.create_tables()

workspace_repo = WorkspaceRepository(database_url=DB_URL)
workspace_repo.create_tables()

account_proposal_repo = AccountProposalRepository(database_url=DB_URL)
account_proposal_repo.create_tables()

agent_observability_repo = AgentObservabilityRepository(database_url=DB_URL)
agent_observability_repo.create_tables()
