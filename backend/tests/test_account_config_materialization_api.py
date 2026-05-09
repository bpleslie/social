from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def _proposal_payload() -> dict:
    return {
        "suggested_handle": "@aiprod.playbook",
        "primary_niche": "AI Tools & Productivity",
        "content_style": "clean cinematic",
        "voice": "light practical",
        "publishing_mode": "manual_approval",
        "confidence": 0.84,
        "risk_level": "low",
        "cta_preferences": ["save this", "share with a friend"],
        "banned_terms": ["guaranteed"],
        "banned_topics": ["controversial"],
        "preferred_formats": ["reel", "carousel"],
        "posts_per_niche": 2,
    }


def test_materialize_account_config_preview_mode():
    resp = client.post(
        "/api/v1/workspaces/ws_mat_preview/agent/account-config:materialize",
        json={
            "proposal": _proposal_payload(),
            "create_account": False,
        },
    )

    assert resp.status_code == 200
    payload = resp.json()
    assert payload["account"] is None
    assert payload["materialized_config"]["workspace_id"] == "ws_mat_preview"
    assert payload["materialized_config"]["account_id"].startswith("acc_preview_")
    assert payload["agent_inputs"]["concept"]["niche"] == "AI Tools & Productivity"


def test_materialize_account_config_create_account_mode():
    resp = client.post(
        "/api/v1/workspaces/ws_mat_create/agent/account-config:materialize",
        json={
            "proposal": _proposal_payload(),
            "create_account": True,
        },
    )

    assert resp.status_code == 200
    payload = resp.json()
    assert payload["account"] is not None
    account_id = payload["account"]["id"]
    assert account_id.startswith("acc_")
    assert payload["materialized_config"]["account_id"] == account_id

    accounts = client.get("/api/v1/accounts", params={"workspace_id": "ws_mat_create"})
    assert accounts.status_code == 200
    list_payload = accounts.json()
    assert list_payload["total"] >= 1
    assert any(item["id"] == account_id for item in list_payload["items"])


def test_materialize_account_config_rejects_duplicate_handle_when_creating_account():
    first = client.post(
        "/api/v1/workspaces/ws_mat_dup/agent/account-config:materialize",
        json={
            "proposal": _proposal_payload(),
            "create_account": True,
        },
    )
    assert first.status_code == 200

    second = client.post(
        "/api/v1/workspaces/ws_mat_dup/agent/account-config:materialize",
        json={
            "proposal": _proposal_payload(),
            "create_account": True,
        },
    )
    assert second.status_code == 409
