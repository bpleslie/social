from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_compliance_check_clear_draft():
    response = client.post(
        "/api/v1/drafts/dr_1/compliance-check",
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["draft_id"] == "dr_1"
    assert payload["compliance_status"] in {"clear", "needs_review", "blocked"}
    assert "violations" in payload
    assert "reason" in payload


def test_compliance_check_draft_not_found():
    response = client.post("/api/v1/drafts/nonexistent/compliance-check")
    assert response.status_code == 404
