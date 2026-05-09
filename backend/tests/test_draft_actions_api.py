from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_approve_draft():
    response = client.post("/api/v1/drafts/dr_1/approve")
    assert response.status_code == 200
    payload = response.json()
    assert payload["draft_id"] == "dr_1"
    assert payload["status"] == "approved"


def test_reject_draft():
    response = client.post(
        "/api/v1/drafts/dr_1/reject",
        json={"reason": "off-brand content"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["draft_id"] == "dr_1"
    assert payload["status"] == "rejected"
    assert payload["reason"] == "off-brand content"


def test_approve_draft_not_found():
    response = client.post("/api/v1/drafts/nonexistent/approve")
    assert response.status_code == 404
