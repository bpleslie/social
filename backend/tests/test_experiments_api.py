from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_get_account_experiments_summary_shape():
    response = client.get("/api/v1/accounts/acc_1/experiments")
    assert response.status_code == 200

    payload = response.json()
    assert set(payload.keys()) == {"items", "total_active", "total_completed"}
    assert isinstance(payload["items"], list)

    if payload["items"]:
        item = payload["items"][0]
        assert set(item.keys()) == {
            "experiment_id",
            "axis",
            "variant_a",
            "variant_b",
            "status",
            "confidence",
            "recommendation",
        }
        assert item["status"] in {"active", "completed"}
