from fastapi.testclient import TestClient
from uuid import uuid4

from app.main import app


client = TestClient(app)


def test_create_and_get_job_run():
    create_resp = client.post(
        "/api/v1/jobs",
        json={
            "account_id": "acc_1",
            "job_type": "validation_6h_job",
            "payload": {"post_run_id": "pr_1"},
        },
    )
    assert create_resp.status_code == 200
    created = create_resp.json()
    assert created["status"] == "queued"

    get_resp = client.get(f"/api/v1/jobs/{created['id']}")
    assert get_resp.status_code == 200
    fetched = get_resp.json()
    assert fetched["id"] == created["id"]


def test_fail_job_transitions_to_retry_or_dead_letter():
    create_resp = client.post(
        "/api/v1/jobs",
        json={
            "account_id": "acc_1",
            "job_type": "publish_job",
            "payload": {"post_run_id": "pr_2"},
        },
    )
    job_id = create_resp.json()["id"]

    fail_resp = client.post(
        f"/api/v1/jobs/{job_id}/fail",
        json={
            "error_code": "PROVIDER_TIMEOUT",
            "retryable": True,
            "attempt": 1,
        },
    )
    assert fail_resp.status_code == 200
    failed = fail_resp.json()
    assert failed["status"] in {"retry_scheduled", "dead_letter"}
    assert failed["attempt"] >= 1


def test_list_jobs_for_account():
    create_payloads = [
        {"account_id": "acc_list", "job_type": "validation_6h_job", "payload": {"post_run_id": "pr_1"}},
        {"account_id": "acc_list", "job_type": "publish_job", "payload": {"post_run_id": "pr_2"}},
    ]
    for payload in create_payloads:
        resp = client.post("/api/v1/jobs", json=payload)
        assert resp.status_code == 200

    list_resp = client.get("/api/v1/jobs", params={"account_id": "acc_list"})
    assert list_resp.status_code == 200
    data = list_resp.json()
    assert data["total"] >= 2
    assert all(item["account_id"] == "acc_list" for item in data["items"])


def test_list_jobs_supports_pagination_and_sorting():
    account_id = f"acc_page_{uuid4().hex[:8]}"
    payloads = [
        {"account_id": account_id, "job_type": "z_job", "payload": {"post_run_id": "pr_1"}},
        {"account_id": account_id, "job_type": "a_job", "payload": {"post_run_id": "pr_2"}},
        {"account_id": account_id, "job_type": "m_job", "payload": {"post_run_id": "pr_3"}},
    ]

    for payload in payloads:
        response = client.post("/api/v1/jobs", json=payload)
        assert response.status_code == 200

    first_page = client.get(
        "/api/v1/jobs",
        params={
            "account_id": account_id,
            "page": 1,
            "page_size": 2,
            "sort": "job_type_asc",
        },
    )
    assert first_page.status_code == 200
    first_payload = first_page.json()
    assert first_payload["total"] == 3
    assert first_payload["page"] == 1
    assert first_payload["page_size"] == 2
    assert [item["job_type"] for item in first_payload["items"]] == ["a_job", "m_job"]

    second_page = client.get(
        "/api/v1/jobs",
        params={
            "account_id": account_id,
            "page": 2,
            "page_size": 2,
            "sort": "job_type_asc",
        },
    )
    assert second_page.status_code == 200
    second_payload = second_page.json()
    assert [item["job_type"] for item in second_payload["items"]] == ["z_job"]


def test_list_jobs_supports_status_filter():
    account_id = f"acc_filter_{uuid4().hex[:8]}"

    queued = client.post(
        "/api/v1/jobs",
        json={
            "account_id": account_id,
            "job_type": "publish_job",
            "payload": {"post_run_id": "pr_queued"},
        },
    )
    assert queued.status_code == 200

    dead = client.post(
        "/api/v1/jobs",
        json={
            "account_id": account_id,
            "job_type": "publish_job",
            "payload": {"post_run_id": "pr_dead"},
        },
    )
    assert dead.status_code == 200
    dead_job_id = dead.json()["id"]

    fail_resp = client.post(
        f"/api/v1/jobs/{dead_job_id}/fail",
        json={"error_code": "MANUAL_FAIL", "retryable": False, "attempt": 1},
    )
    assert fail_resp.status_code == 200
    assert fail_resp.json()["status"] == "dead_letter"

    filtered = client.get(
        "/api/v1/jobs",
        params={
            "account_id": account_id,
            "status": "dead_letter",
        },
    )
    assert filtered.status_code == 200
    payload = filtered.json()
    assert payload["total"] == 1
    assert payload["items"][0]["id"] == dead_job_id
    assert payload["items"][0]["status"] == "dead_letter"


def test_list_jobs_rejects_invalid_status_filter():
    response = client.get(
        "/api/v1/jobs",
        params={
            "account_id": "acc_1",
            "status": "not_a_valid_status",
        },
    )
    assert response.status_code == 422


def test_list_jobs_rejects_invalid_sort():
    response = client.get(
        "/api/v1/jobs",
        params={
            "account_id": "acc_1",
            "sort": "not_a_valid_sort",
        },
    )
    assert response.status_code == 422
