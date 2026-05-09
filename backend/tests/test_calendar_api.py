from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_get_account_calendar_shape():
    response = client.get("/api/v1/accounts/acc_1/calendar")
    assert response.status_code == 200

    payload = response.json()
    assert set(payload.keys()) == {"items", "total"}
    assert isinstance(payload["items"], list)

    if payload["items"]:
        item = payload["items"][0]
        assert set(item.keys()) == {
            "slot_id",
            "draft_id",
            "scheduled_at",
            "status",
            "niche",
            "format",
        }
        assert item["status"] in {"scheduled", "published", "cancelled"}
