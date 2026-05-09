from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Dict


class JobRunnerService:
    def __init__(self, max_attempts: int = 5) -> None:
        self.max_attempts = max_attempts

    def record_failure(
        self,
        job_id: str,
        job_type: str,
        attempt: int,
        error_code: str,
        retryable: bool,
    ) -> Dict[str, object]:
        if (not retryable) or attempt >= self.max_attempts:
            return {
                "job_id": job_id,
                "job_type": job_type,
                "status": "dead_letter",
                "attempt": attempt,
                "error_code": error_code,
                "retryable": retryable,
            }

        next_attempt = attempt + 1
        backoff_minutes = 2 ** min(attempt, 6)
        next_retry_at = datetime.now(timezone.utc) + timedelta(minutes=backoff_minutes)
        return {
            "job_id": job_id,
            "job_type": job_type,
            "status": "retry_scheduled",
            "attempt": next_attempt,
            "error_code": error_code,
            "retryable": retryable,
            "next_retry_at": next_retry_at.isoformat(),
        }
