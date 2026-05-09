from __future__ import annotations

from hashlib import sha1
import json
import os
import time
from urllib import error
from urllib import request


class MediaProviderAdapter:
    """Media generation adapter with real-provider support and safe local fallback.

    Modes:
    - simulate: deterministic preview links only
    - replicate: call Replicate API using configured model versions
    - auto: replicate when configured, otherwise simulate
    """

    def __init__(self) -> None:
        self.mode = os.getenv("MEDIA_GENERATION_MODE", "auto").lower()
        self.replicate_token = os.getenv("REPLICATE_API_TOKEN", "").strip()
        self.replicate_image_version = os.getenv("REPLICATE_IMAGE_MODEL_VERSION", "").strip()
        self.replicate_video_version = os.getenv("REPLICATE_VIDEO_MODEL_VERSION", "").strip()
        self.replicate_rate_limit_max_retries = max(0, int(os.getenv("REPLICATE_RATE_LIMIT_MAX_RETRIES", "2")))
        self.replicate_rate_limit_base_delay_seconds = max(
            0.5,
            float(os.getenv("REPLICATE_RATE_LIMIT_BASE_DELAY_SECONDS", "2.0")),
        )
        self.replicate_rate_limit_max_delay_seconds = max(
            self.replicate_rate_limit_base_delay_seconds,
            float(os.getenv("REPLICATE_RATE_LIMIT_MAX_DELAY_SECONDS", "12.0")),
        )
        self.allow_prediction_polling = os.getenv("ALLOW_MEDIA_PREDICTION_POLLING", "false").lower() in {
            "1",
            "true",
            "yes",
            "on",
        }

    def generate_asset(self, *, asset_type: str, prompt: str, seed: str) -> dict[str, object]:
        if self._should_use_replicate(asset_type):
            try:
                return self._generate_with_replicate_with_backoff(asset_type=asset_type, prompt=prompt)
            except Exception as exc:
                error_message = self._error_message_for(exc)
                retry_count = int(getattr(exc, "retry_count", 0) or 0)
                is_rate_limited = self._is_rate_limited_error(exc=exc, error_message=error_message)
                if self.mode == "replicate" or error_message.startswith("Replicate HTTP 402"):
                    # In strict replicate mode, do not mask provider failures with seeded placeholders.
                    return self._replicate_failed_asset(
                        error_message,
                        rate_limited=is_rate_limited,
                        retry_count=retry_count,
                    )

                # Auto mode falls back for UX continuity, but surfaces the provider failure.
                fallback = self._generate_simulated(asset_type=asset_type, prompt=prompt, seed=seed)
                fallback["provider_error"] = error_message
                fallback["rate_limited"] = is_rate_limited
                fallback["retry_count"] = retry_count
                return fallback

        if self.mode == "replicate":
            return self._replicate_failed_asset(
                "Replicate is not configured: set REPLICATE_API_TOKEN and model versions.",
            )

        if self.mode == "auto" and not self.replicate_token:
            fallback = self._generate_simulated(asset_type=asset_type, prompt=prompt, seed=seed)
            fallback["provider_error"] = "Replicate not configured: using simulated preview assets."
            return fallback

        return self._generate_simulated(asset_type=asset_type, prompt=prompt, seed=seed)

    def poll_prediction(self, *, prediction_url: str) -> dict[str, object]:
        if not self.allow_prediction_polling:
            return self._replicate_failed_asset(
                "Prediction polling is disabled. Replicate usage is restricted to the generate flow."
            )
        if "https://api.replicate.com/v1/predictions/" not in prediction_url:
            return self._replicate_failed_asset("Invalid prediction URL")
        if not self.replicate_token:
            return self._replicate_failed_asset("Replicate is not configured")

        req = request.Request(
            prediction_url,
            method="GET",
            headers={
                "Authorization": f"Bearer {self.replicate_token}",
                "Content-Type": "application/json",
            },
        )
        try:
            with request.urlopen(req, timeout=30) as resp:  # noqa: S310 - trusted provider URL
                data = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            return self._replicate_failed_asset(self._error_message_for(exc))

        status = str(data.get("status") or "processing")
        output = data.get("output")
        if isinstance(output, list) and output:
            asset_url = str(output[0])
        elif isinstance(output, str):
            asset_url = output
        else:
            asset_url = str((data.get("urls") or {}).get("get") or prediction_url)

        provider_error = ""
        if status in {"failed", "canceled"}:
            provider_error = str(data.get("error") or "Replicate generation failed")
            asset_url = ""

        return {
            "provider": "replicate",
            "generation_status": status,
            "asset_url": asset_url,
            "provider_error": provider_error,
            "rate_limited": False,
            "retry_count": 0,
        }

    def _should_use_replicate(self, asset_type: str) -> bool:
        if self.mode == "simulate":
            return False
        if self.mode == "replicate":
            return bool(self.replicate_token and self._version_for(asset_type))
        # auto
        return bool(self.replicate_token and self._version_for(asset_type))

    def _version_for(self, asset_type: str) -> str:
        return self.replicate_video_version if asset_type == "video" else self.replicate_image_version

    def _generate_with_replicate(self, *, asset_type: str, prompt: str) -> dict[str, object]:
        version = self._version_for(asset_type)
        if not version:
            raise RuntimeError("Replicate model version is not configured")

        payload = {
            "version": version,
            "input": {
                "prompt": prompt,
                # Use broadly supported portrait ratio for image models.
                "aspect_ratio": "9:16" if asset_type == "video" else "2:3",
            },
        }
        req = request.Request(
            "https://api.replicate.com/v1/predictions",
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": f"Bearer {self.replicate_token}",
                "Content-Type": "application/json",
                # Wait for short generations when possible; API may still return async status.
                "Prefer": "wait=30",
            },
        )
        with request.urlopen(req, timeout=45) as resp:  # noqa: S310 - trusted provider URL
            data = json.loads(resp.read().decode("utf-8"))

        output = data.get("output")
        if isinstance(output, list) and output:
            asset_url = str(output[0])
        elif isinstance(output, str):
            asset_url = output
        else:
            # If generation is async, expose poll URL for downstream fetch if needed.
            asset_url = str((data.get("urls") or {}).get("get") or "")

        return {
            "provider": "replicate",
            "generation_status": str(data.get("status") or "processing"),
            "asset_url": asset_url,
            "rate_limited": False,
            "retry_count": 0,
        }

    def _generate_with_replicate_with_backoff(self, *, asset_type: str, prompt: str) -> dict[str, object]:
        last_exc: Exception | None = None
        max_attempts = self.replicate_rate_limit_max_retries + 1
        retry_count = 0
        for attempt in range(max_attempts):
            try:
                result = self._generate_with_replicate(asset_type=asset_type, prompt=prompt)
                result["rate_limited"] = retry_count > 0
                result["retry_count"] = retry_count
                return result
            except error.HTTPError as exc:
                last_exc = exc
                if exc.code != 429 or attempt >= self.replicate_rate_limit_max_retries:
                    setattr(exc, "retry_count", retry_count)
                    raise
                delay_seconds = self._retry_delay_seconds(exc=exc, attempt=attempt)
                retry_count += 1
                time.sleep(delay_seconds)

        # Defensive fallback: loop should always return or raise.
        if last_exc is not None:
            setattr(last_exc, "retry_count", retry_count)
            raise last_exc
        raise RuntimeError("Replicate generation failed without exception details")

    @staticmethod
    def _is_rate_limited_error(*, exc: Exception, error_message: str) -> bool:
        if isinstance(exc, error.HTTPError) and exc.code == 429:
            return True
        normalized = error_message.lower()
        return normalized.startswith("replicate http 429") or "rate limit" in normalized or "throttled" in normalized

    def _retry_delay_seconds(self, *, exc: error.HTTPError, attempt: int) -> float:
        retry_after_header = ""
        if exc.headers is not None:
            retry_after_header = str(exc.headers.get("Retry-After") or "").strip()

        try:
            retry_after_seconds = float(retry_after_header)
        except ValueError:
            retry_after_seconds = 0.0

        if retry_after_seconds > 0:
            return min(retry_after_seconds, self.replicate_rate_limit_max_delay_seconds)

        exponential = self.replicate_rate_limit_base_delay_seconds * (2 ** attempt)
        return min(exponential, self.replicate_rate_limit_max_delay_seconds)

    @staticmethod
    def _error_message_for(exc: Exception) -> str:
        if isinstance(exc, error.HTTPError):
            body = ""
            try:
                raw = exc.read().decode("utf-8")
                parsed = json.loads(raw)
                detail = parsed.get("detail")
                title = parsed.get("title")
                if detail and title:
                    body = f"{title}: {detail}"
                elif detail:
                    body = str(detail)
                elif title:
                    body = str(title)
                else:
                    body = raw
            except Exception:
                body = ""
            if body:
                return f"Replicate HTTP {exc.code}: {body}"
            return f"Replicate HTTP {exc.code}"
        return str(exc) or exc.__class__.__name__

    def _generate_simulated(self, *, asset_type: str, prompt: str, seed: str) -> dict[str, object]:
        key = sha1(f"{asset_type}:{prompt}:{seed}".encode("utf-8")).hexdigest()[:12]

        if asset_type == "video":
            return {
                "provider": "runway-sim",
                "generation_status": "preview_ready",
                "asset_url": f"https://samplelib.com/lib/preview/mp4/sample-5s.mp4?seed={key}",
                "rate_limited": False,
                "retry_count": 0,
            }

        return {
            "provider": "midjourney-sim",
            "generation_status": "preview_ready",
            "asset_url": f"https://picsum.photos/seed/{key}/1080/1350",
            "rate_limited": False,
            "retry_count": 0,
        }

    @staticmethod
    def _replicate_failed_asset(
        error_message: str,
        *,
        rate_limited: bool = False,
        retry_count: int = 0,
    ) -> dict[str, object]:
        return {
            "provider": "replicate",
            "generation_status": "failed",
            "asset_url": "",
            "provider_error": error_message,
            "rate_limited": rate_limited,
            "retry_count": retry_count,
        }
