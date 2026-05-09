from __future__ import annotations

from datetime import datetime, timezone
import html
import json
import os
import re
from urllib import error
from urllib import parse
from urllib import request

from app.schemas.instagram import InstagramHandleAvailabilityResponse


class InstagramHandleAvailabilityService:
    """Best-effort Instagram handle availability checks via public profile lookup."""

    _USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9._]{1,30}$")

    def __init__(self) -> None:
        self.timeout_seconds = float(os.getenv("INSTAGRAM_HANDLE_CHECK_TIMEOUT_SECONDS", "8.0"))
        self.web_app_id = os.getenv("INSTAGRAM_WEB_APP_ID", "936619743392459")

    def check_handle(self, *, handle: str) -> InstagramHandleAvailabilityResponse:
        username = handle.strip().lstrip("@")
        normalized_handle = f"@{username}" if username else handle.strip()
        checked_at = datetime.now(timezone.utc).isoformat()

        if not self._USERNAME_PATTERN.fullmatch(username):
            return InstagramHandleAvailabilityResponse(
                handle=normalized_handle,
                username=username,
                status="invalid",
                is_available=None,
                checked_at=checked_at,
                source="instagram_web_profile_info",
                rate_limited=False,
                detail="Handle must be 1-30 chars using letters, numbers, underscore, or period.",
            )

        profile_url = (
            "https://www.instagram.com/api/v1/users/web_profile_info/?username="
            f"{parse.quote(username)}"
        )
        req = request.Request(
            profile_url,
            method="GET",
            headers={
                "User-Agent": "Mozilla/5.0",
                "Accept": "application/json",
                "x-ig-app-id": self.web_app_id,
            },
        )

        try:
            with request.urlopen(req, timeout=self.timeout_seconds) as resp:  # noqa: S310 - trusted provider URL
                body = json.loads(resp.read().decode("utf-8"))
        except error.HTTPError as exc:
            if exc.code == 404:
                return InstagramHandleAvailabilityResponse(
                    handle=normalized_handle,
                    username=username,
                    status="likely_available",
                    is_available=True,
                    checked_at=checked_at,
                    source="instagram_web_profile_info",
                    rate_limited=False,
                    detail="Instagram profile not found for this username.",
                )
            if exc.code == 429:
                return InstagramHandleAvailabilityResponse(
                    handle=normalized_handle,
                    username=username,
                    status="unknown",
                    is_available=None,
                    checked_at=checked_at,
                    source="instagram_web_profile_info",
                    rate_limited=True,
                    detail="Rate limited by Instagram. Try again shortly.",
                )
            if exc.code in (401, 403):
                fallback = self._check_profile_page_title(
                    username=username,
                    normalized_handle=normalized_handle,
                    checked_at=checked_at,
                    primary_http_code=exc.code,
                )
                if fallback is not None:
                    return fallback
            return InstagramHandleAvailabilityResponse(
                handle=normalized_handle,
                username=username,
                status="unknown",
                is_available=None,
                checked_at=checked_at,
                source="instagram_web_profile_info",
                rate_limited=False,
                detail=f"Instagram lookup failed with HTTP {exc.code}.",
            )
        except Exception:
            return InstagramHandleAvailabilityResponse(
                handle=normalized_handle,
                username=username,
                status="unknown",
                is_available=None,
                checked_at=checked_at,
                source="instagram_web_profile_info",
                rate_limited=False,
                detail="Instagram lookup failed due to a network or parsing error.",
            )

        user = (body.get("data") or {}).get("user") if isinstance(body, dict) else None
        if user:
            return InstagramHandleAvailabilityResponse(
                handle=normalized_handle,
                username=username,
                status="taken",
                is_available=False,
                checked_at=checked_at,
                source="instagram_web_profile_info",
                rate_limited=False,
                detail="Instagram profile exists for this username.",
            )

        return InstagramHandleAvailabilityResponse(
            handle=normalized_handle,
            username=username,
            status="unknown",
            is_available=None,
            checked_at=checked_at,
            source="instagram_web_profile_info",
            rate_limited=False,
            detail="Instagram response did not include a definitive profile match.",
        )

    def _check_profile_page_title(
        self,
        *,
        username: str,
        normalized_handle: str,
        checked_at: str,
        primary_http_code: int,
    ) -> InstagramHandleAvailabilityResponse | None:
        profile_page_url = f"https://www.instagram.com/{parse.quote(username)}/"
        profile_req = request.Request(
            profile_page_url,
            method="GET",
            headers={
                "User-Agent": "Mozilla/5.0",
                "Accept": "text/html",
            },
        )

        try:
            with request.urlopen(profile_req, timeout=self.timeout_seconds) as resp:  # noqa: S310 - trusted provider URL
                page_html = resp.read().decode("utf-8", errors="ignore")
        except error.HTTPError as exc:
            if exc.code == 429:
                return InstagramHandleAvailabilityResponse(
                    handle=normalized_handle,
                    username=username,
                    status="unknown",
                    is_available=None,
                    checked_at=checked_at,
                    source="instagram_profile_page_title",
                    rate_limited=True,
                    detail="Rate limited by Instagram while applying fallback profile-page lookup.",
                )
            return InstagramHandleAvailabilityResponse(
                handle=normalized_handle,
                username=username,
                status="unknown",
                is_available=None,
                checked_at=checked_at,
                source="instagram_profile_page_title",
                rate_limited=False,
                detail=(
                    "Instagram lookup failed with HTTP "
                    f"{primary_http_code}, and fallback profile-page lookup returned HTTP {exc.code}."
                ),
            )
        except Exception:
            return InstagramHandleAvailabilityResponse(
                handle=normalized_handle,
                username=username,
                status="unknown",
                is_available=None,
                checked_at=checked_at,
                source="instagram_profile_page_title",
                rate_limited=False,
                detail=(
                    "Instagram lookup failed with HTTP "
                    f"{primary_http_code}, and fallback profile-page lookup failed due to a network or parsing error."
                ),
            )

        title_match = re.search(r"<title>(.*?)</title>", page_html, flags=re.IGNORECASE | re.DOTALL)
        if not title_match:
            return InstagramHandleAvailabilityResponse(
                handle=normalized_handle,
                username=username,
                status="unknown",
                is_available=None,
                checked_at=checked_at,
                source="instagram_profile_page_title",
                rate_limited=False,
                detail=(
                    "Instagram lookup failed with HTTP "
                    f"{primary_http_code}, and fallback profile-page lookup could not parse a page title."
                ),
            )

        page_title = html.unescape(title_match.group(1)).strip()
        compact_title = " ".join(page_title.split())
        lower_title = compact_title.lower()
        expected_handle_fragment = f"(@{username.lower()})"

        if expected_handle_fragment in lower_title:
            return InstagramHandleAvailabilityResponse(
                handle=normalized_handle,
                username=username,
                status="taken",
                is_available=False,
                checked_at=checked_at,
                source="instagram_profile_page_title",
                rate_limited=False,
                detail=(
                    "Primary Instagram API lookup returned unauthorized, but profile-page title matches this username."
                ),
            )

        if lower_title == "instagram" or "page isn't available" in lower_title:
            return InstagramHandleAvailabilityResponse(
                handle=normalized_handle,
                username=username,
                status="likely_available",
                is_available=True,
                checked_at=checked_at,
                source="instagram_profile_page_title",
                rate_limited=False,
                detail=(
                    "Primary Instagram API lookup returned unauthorized; fallback profile-page title did not show a profile match."
                ),
            )

        return InstagramHandleAvailabilityResponse(
            handle=normalized_handle,
            username=username,
            status="unknown",
            is_available=None,
            checked_at=checked_at,
            source="instagram_profile_page_title",
            rate_limited=False,
            detail=(
                "Primary Instagram API lookup returned unauthorized, and fallback profile-page title was inconclusive."
            ),
        )
