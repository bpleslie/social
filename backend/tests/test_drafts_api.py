from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_get_account_draft_queue_shape():
    response = client.get("/api/v1/accounts/acc_1/drafts")
    assert response.status_code == 200

    payload = response.json()
    assert set(payload.keys()) == {"items", "total"}
    assert isinstance(payload["items"], list)

    if payload["items"]:
        item = payload["items"][0]
        assert set(item.keys()) == {
            "draft_id",
            "niche",
            "format",
            "hook",
            "status",
            "compliance_status",
            "created_at",
        }
        assert item["status"] in {"pending_review", "approved", "rejected"}
        assert item["compliance_status"] in {"clear", "needs_review", "blocked"}
