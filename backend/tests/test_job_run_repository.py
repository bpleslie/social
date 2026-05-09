from app.db.repositories import SqlJobRunRepository


def test_job_run_repository_records_and_updates_status():
    repo = SqlJobRunRepository(database_url="sqlite+pysqlite:///:memory:")
    repo.create_tables()

    created = repo.create_job_run(
        account_id="acc_1",
        job_type="validation_6h_job",
        payload={"post_run_id": "pr_1"},
    )

    assert created["status"] == "queued"

    updated = repo.update_job_run(
        job_id=created["id"],
        status="running",
        attempt=2,
        result={"ok": True},
    )
    assert updated["status"] == "running"
    assert updated["attempt"] == 2
    assert updated["result"]["ok"] is True
