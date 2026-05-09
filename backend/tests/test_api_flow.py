from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_niche_plan_generate_and_approve_flow():
    create_resp = client.post(
        "/api/v1/accounts/acc_1/niche-plan:generate",
        json={"planning_date": "2026-05-04", "max_niches": 10},
    )
    assert create_resp.status_code == 200
    payload = create_resp.json()
    assert payload["status"] == "pending_approval"
    plan_id = payload["plan_id"]

    approve_resp = client.post(
        f"/api/v1/niche-plans/{plan_id}/approve",
        json={"approved_niches": [payload["recommended_niches"][0]["name"]], "notes": "go"},
    )
    assert approve_resp.status_code == 200
    approved = approve_resp.json()
    assert approved["status"] == "approved"
    assert approved["approved_niches"]


def test_validation_endpoint_returns_label():
    resp = client.post(
        "/api/v1/post-runs/pr_1/validate",
        json={
            "window": "6h",
            "metrics": {
                "reach": 10000,
                "saves": 500,
                "shares": 300,
                "video_starts": 8000,
                "video_completions": 3600,
                "likes": 1500,
                "comments": 140,
            },
        },
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["label"] in {"winner", "neutral", "underperformer"}


def test_cors_preflight_allows_frontend_origin():
    response = client.options(
        "/api/v1/accounts",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:3000"
