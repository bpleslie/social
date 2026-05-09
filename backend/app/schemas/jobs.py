from __future__ import annotations

from pydantic import BaseModel


class CreateJobRunRequest(BaseModel):
    account_id: str
    job_type: str
    payload: dict


class JobRunResponse(BaseModel):
    id: str
    account_id: str
    job_type: str
    status: str
    payload: dict
    result: dict | None
    attempt: int
    error_message: str | None
    created_at: str


class ListJobRunsResponse(BaseModel):
    items: list[JobRunResponse]
    total: int
    page: int = 1
    page_size: int = 25


class FailJobRequest(BaseModel):
    error_code: str
    retryable: bool
    attempt: int


class FailJobResponse(BaseModel):
    job_id: str
    job_type: str
    status: str
    attempt: int
    error_code: str
    retryable: bool
    next_retry_at: str | None = None
