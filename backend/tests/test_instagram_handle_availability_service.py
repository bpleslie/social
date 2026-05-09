from __future__ import annotations

from io import BytesIO
from urllib.error import HTTPError

from app.services.instagram_handle_availability_service import InstagramHandleAvailabilityService


class _FakeHTTPResponse:
    def __init__(self, body: str) -> None:
        self._body = body.encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> "_FakeHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


def test_check_handle_falls_back_to_profile_title_taken(monkeypatch):
    service = InstagramHandleAvailabilityService()

    def fake_urlopen(req, timeout):
        url = req.full_url
        if "web_profile_info" in url:
            raise HTTPError(url=url, code=401, msg="Unauthorized", hdrs=None, fp=BytesIO(b""))
        if "/instagram/" in url:
            return _FakeHTTPResponse(
                "<html><head><title>Instagram (@instagram) • Instagram photos and videos</title></head></html>"
            )
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr("app.services.instagram_handle_availability_service.request.urlopen", fake_urlopen)

    result = service.check_handle(handle="@instagram")
    assert result.status == "taken"
    assert result.is_available is False
    assert result.source == "instagram_profile_page_title"
    assert result.rate_limited is False


def test_check_handle_falls_back_to_profile_title_likely_available(monkeypatch):
    service = InstagramHandleAvailabilityService()
    username = "newhandle_1234567890"

    def fake_urlopen(req, timeout):
        url = req.full_url
        if "web_profile_info" in url:
            raise HTTPError(url=url, code=401, msg="Unauthorized", hdrs=None, fp=BytesIO(b""))
        if f"/{username}/" in url:
            return _FakeHTTPResponse("<html><head><title>Instagram</title></head></html>")
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr("app.services.instagram_handle_availability_service.request.urlopen", fake_urlopen)

    result = service.check_handle(handle=f"@{username}")
    assert result.status == "likely_available"
    assert result.is_available is True
    assert result.source == "instagram_profile_page_title"
    assert result.rate_limited is False


def test_check_handle_fallback_rate_limited(monkeypatch):
    service = InstagramHandleAvailabilityService()

    def fake_urlopen(req, timeout):
        url = req.full_url
        if "web_profile_info" in url:
            raise HTTPError(url=url, code=401, msg="Unauthorized", hdrs=None, fp=BytesIO(b""))
        if "/instagram/" in url:
            raise HTTPError(url=url, code=429, msg="Too Many Requests", hdrs=None, fp=BytesIO(b""))
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr("app.services.instagram_handle_availability_service.request.urlopen", fake_urlopen)

    result = service.check_handle(handle="@instagram")
    assert result.status == "unknown"
    assert result.is_available is None
    assert result.source == "instagram_profile_page_title"
    assert result.rate_limited is True
