from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_get_scheduler_slots_shape():
    response = client.get("/api/v1/accounts/acc_1/scheduler/recommendations")
    assert response.status_code == 200

    payload = response.json()
    assert set(payload.keys()) == {"slots", "generated_at"}
    assert isinstance(payload["slots"], list)

    if payload["slots"]:
        slot = payload["slots"][0]
        assert "format" in slot
        assert "scheduled_at" in slot
        assert slot["format"] in {"reel", "carousel"}


def test_get_optimizer_weights_shape():
    response = client.get("/api/v1/accounts/acc_1/optimizer/weights")
    assert response.status_code == 200

    payload = response.json()
    assert set(payload.keys()) == {"niches", "formats", "hook_styles", "updated_at"}
    assert isinstance(payload["niches"], dict)
    assert isinstance(payload["formats"], dict)
    assert isinstance(payload["hook_styles"], dict)
