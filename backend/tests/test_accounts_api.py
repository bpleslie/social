from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_create_list_and_update_account_flow():
    create_resp = client.post(
        "/api/v1/accounts",
        json={
            "workspace_id": "ws_1",
            "platform": "instagram",
            "handle": "@scale_ops",
            "publishing_mode": "manual_approval",
        },
    )
    assert create_resp.status_code == 200
    created = create_resp.json()
    account_id = created["id"]
    assert created["publishing_mode"] == "manual_approval"

    list_resp = client.get("/api/v1/accounts", params={"workspace_id": "ws_1"})
    assert list_resp.status_code == 200
    listing = list_resp.json()
    assert listing["total"] >= 1

    patch_resp = client.patch(
        f"/api/v1/accounts/{account_id}",
        json={"publishing_mode": "full_autonomous", "is_enabled": False},
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["publishing_mode"] == "full_autonomous"
    assert updated["is_enabled"] is False


def test_list_accounts_supports_pagination_and_sorting():
    for handle in ["@zeta", "@alpha", "@mango"]:
        response = client.post(
            "/api/v1/accounts",
            json={
                "workspace_id": "ws_page",
                "platform": "instagram",
                "handle": handle,
                "publishing_mode": "manual_approval",
            },
        )
        assert response.status_code == 200

    first_page = client.get(
        "/api/v1/accounts",
        params={
            "workspace_id": "ws_page",
            "page": 1,
            "page_size": 2,
            "sort": "handle_asc",
        },
    )
    assert first_page.status_code == 200
    first_payload = first_page.json()
    assert first_payload["total"] == 3
    assert first_payload["page"] == 1
    assert first_payload["page_size"] == 2
    assert [item["handle"] for item in first_payload["items"]] == ["@alpha", "@mango"]

    second_page = client.get(
        "/api/v1/accounts",
        params={
            "workspace_id": "ws_page",
            "page": 2,
            "page_size": 2,
            "sort": "handle_asc",
        },
    )
    assert second_page.status_code == 200
    second_payload = second_page.json()
    assert [item["handle"] for item in second_payload["items"]] == ["@zeta"]


def test_create_account_rejects_invalid_handle():
    response = client.post(
        "/api/v1/accounts",
        json={
            "workspace_id": "ws_1",
            "platform": "instagram",
            "handle": "bad handle",
            "publishing_mode": "manual_approval",
        },
    )

    assert response.status_code == 422


def test_create_account_rejects_overlong_handle():
    response = client.post(
        "/api/v1/accounts",
        json={
            "workspace_id": "ws_1",
            "platform": "instagram",
            "handle": "@" + ("a" * 40),
            "publishing_mode": "manual_approval",
        },
    )

    assert response.status_code == 422


def test_create_account_rejects_duplicate_handle_in_same_workspace():
    first = client.post(
        "/api/v1/accounts",
        json={
            "workspace_id": "ws_dup",
            "platform": "instagram",
            "handle": "@same_handle",
            "publishing_mode": "manual_approval",
        },
    )
    assert first.status_code == 200

    second = client.post(
        "/api/v1/accounts",
        json={
            "workspace_id": "ws_dup",
            "platform": "instagram",
            "handle": "@same_handle",
            "publishing_mode": "manual_approval",
        },
    )
    assert second.status_code == 409


def test_create_account_allows_same_handle_in_different_workspace():
    first = client.post(
        "/api/v1/accounts",
        json={
            "workspace_id": "ws_dup_a",
            "platform": "instagram",
            "handle": "@shared_handle",
            "publishing_mode": "manual_approval",
        },
    )
    assert first.status_code == 200

    second = client.post(
        "/api/v1/accounts",
        json={
            "workspace_id": "ws_dup_b",
            "platform": "instagram",
            "handle": "@shared_handle",
            "publishing_mode": "manual_approval",
        },
    )
    assert second.status_code == 200


def test_list_accounts_rejects_invalid_sort():
    response = client.get(
        "/api/v1/accounts",
        params={
            "workspace_id": "ws_1",
            "sort": "not_a_valid_sort",
        },
    )
    assert response.status_code == 422


def test_list_accounts_supports_is_enabled_filter():
    create_resp = client.post(
        "/api/v1/accounts",
        json={
            "workspace_id": "ws_enabled_filter",
            "platform": "instagram",
            "handle": "@enabled_one",
            "publishing_mode": "manual_approval",
        },
    )
    assert create_resp.status_code == 200
    account_id = create_resp.json()["id"]

    disable_resp = client.patch(
        f"/api/v1/accounts/{account_id}",
        json={"is_enabled": False},
    )
    assert disable_resp.status_code == 200

    enabled_resp = client.get(
        "/api/v1/accounts",
        params={"workspace_id": "ws_enabled_filter", "is_enabled": True},
    )
    assert enabled_resp.status_code == 200
    assert enabled_resp.json()["total"] == 0

    disabled_resp = client.get(
        "/api/v1/accounts",
        params={"workspace_id": "ws_enabled_filter", "is_enabled": False},
    )
    assert disabled_resp.status_code == 200
    payload = disabled_resp.json()
    assert payload["total"] == 1
    assert payload["items"][0]["is_enabled"] is False
