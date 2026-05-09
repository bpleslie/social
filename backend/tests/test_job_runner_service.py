from app.services.job_runner_service import JobRunnerService


def test_retryable_failure_increments_attempt_and_sets_retry_status():
    service = JobRunnerService(max_attempts=3)
    state = service.record_failure(
        job_id="job_1",
        job_type="publish_job",
        attempt=1,
        error_code="PROVIDER_TIMEOUT",
        retryable=True,
    )

    assert state["status"] == "retry_scheduled"
    assert state["attempt"] == 2
    assert state["retryable"] is True


def test_non_retryable_failure_goes_dead_letter():
    service = JobRunnerService(max_attempts=3)
    state = service.record_failure(
        job_id="job_2",
        job_type="publish_job",
        attempt=1,
        error_code="COMPLIANCE_BLOCKED",
        retryable=False,
    )

    assert state["status"] == "dead_letter"
    assert state["attempt"] == 1


def test_failure_exceeding_max_attempts_goes_dead_letter():
    service = JobRunnerService(max_attempts=3)
    state = service.record_failure(
        job_id="job_3",
        job_type="validation_6h_job",
        attempt=3,
        error_code="NETWORK_TIMEOUT",
        retryable=True,
    )

    assert state["status"] == "dead_letter"
    assert state["attempt"] == 3
