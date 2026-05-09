from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_insights_summary_returns_expected_shape():
    response = client.get("/api/v1/accounts/acc_1/insights/summary")

    assert response.status_code == 200
    payload = response.json()
    assert payload["period"] == "last_30_days"
    assert isinstance(payload["engagement_score_trend"], list)
    assert isinstance(payload["top_niches"], list)
    assert isinstance(payload["top_templates"], list)
