from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_workspace():
    resp = client.post("/api/v1/workspaces", json={"name": "Acme Corp"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Acme Corp"
    assert data["id"].startswith("ws_")


def test_get_workspace():
    create_resp = client.post("/api/v1/workspaces", json={"name": "Beta LLC"})
    ws_id = create_resp.json()["id"]
    resp = client.get(f"/api/v1/workspaces/{ws_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == ws_id


def test_get_workspace_not_found():
    resp = client.get("/api/v1/workspaces/does_not_exist")
    assert resp.status_code == 404


def test_add_member_and_list():
    ws_id = client.post("/api/v1/workspaces", json={"name": "Gamma Inc"}).json()["id"]
    add_resp = client.post(
        f"/api/v1/workspaces/{ws_id}/members",
        json={"user_id": "u_owner", "role": "owner"},
    )
    assert add_resp.status_code == 201
    assert add_resp.json()["role"] == "owner"

    list_resp = client.get(f"/api/v1/workspaces/{ws_id}/members")
    assert list_resp.status_code == 200
    data = list_resp.json()
    assert data["total"] == 1
    assert data["items"][0]["user_id"] == "u_owner"


def test_add_member_workspace_not_found():
    resp = client.post(
        "/api/v1/workspaces/no_ws/members",
        json={"user_id": "u1", "role": "analyst"},
    )
    assert resp.status_code == 404
