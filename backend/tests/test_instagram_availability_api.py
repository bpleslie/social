from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_instagram_handle_availability_taken(monkeypatch):
    from app.api import routes

    monkeypatch.setattr(
        routes.instagram_handle_availability_service,
        "check_handle",
        lambda *, handle: {
            "handle": "@aiprod.playbook",
            "username": "aiprod.playbook",
            "status": "taken",
            "is_available": False,
            "checked_at": "2026-05-04T00:00:00Z",
            "source": "instagram_web_profile_info",
            "rate_limited": False,
            "detail": "Instagram profile exists for this username.",
        },
    )

    resp = client.get(
        "/api/v1/integrations/instagram/handle-availability",
        params={"handle": "@aiprod.playbook"},
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["status"] == "taken"
    assert payload["is_available"] is False


def test_instagram_handle_availability_likely_available(monkeypatch):
    from app.api import routes

    monkeypatch.setattr(
        routes.instagram_handle_availability_service,
        "check_handle",
        lambda *, handle: {
            "handle": "@newhandle.example",
            "username": "newhandle.example",
            "status": "likely_available",
            "is_available": True,
            "checked_at": "2026-05-04T00:00:00Z",
            "source": "instagram_web_profile_info",
            "rate_limited": False,
            "detail": "Instagram profile not found for this username.",
        },
    )

    resp = client.get(
        "/api/v1/integrations/instagram/handle-availability",
        params={"handle": "@newhandle.example"},
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["status"] == "likely_available"
    assert payload["is_available"] is True


def test_instagram_handle_availability_invalid(monkeypatch):
    from app.api import routes

    monkeypatch.setattr(
        routes.instagram_handle_availability_service,
        "check_handle",
        lambda *, handle: {
            "handle": "@bad handle",
            "username": "bad handle",
            "status": "invalid",
            "is_available": None,
            "checked_at": "2026-05-04T00:00:00Z",
            "source": "instagram_web_profile_info",
            "rate_limited": False,
            "detail": "Handle must be 1-30 chars using letters, numbers, underscore, or period.",
        },
    )

    resp = client.get(
        "/api/v1/integrations/instagram/handle-availability",
        params={"handle": "@bad handle"},
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["status"] == "invalid"
    assert payload["is_available"] is None
