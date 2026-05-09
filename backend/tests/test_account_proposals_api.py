from fastapi.testclient import TestClient
from uuid import uuid4
from urllib.error import HTTPError

from app.main import app


client = TestClient(app)


def test_generate_first_ten_account_proposals():
    resp = client.post("/api/v1/workspaces/ws_review/agent/account-proposals:generate")
    assert resp.status_code == 200

    payload = resp.json()
    assert payload["total"] == 10
    assert len(payload["items"]) == 10

    first = payload["items"][0]
    assert first["proposal_id"].startswith("ap_")
    assert first["suggested_handle"].startswith("@")
    assert first["publishing_mode"] == "manual_approval"
    assert first["risk_level"] in {"low", "medium", "high"}
    assert first["status"] == "proposed"
    assert first["preferred_formats"] == ["reel", "carousel"]
    assert float(first["confidence"]) >= 0.8
    assert len(first["content_types"]) >= 2
    assert len(first["hook_styles"]) >= 2
    assert len(first["example_posts"]) >= 2
    assert len(first["example_captions"]) >= 1
    assert len(first["generated_samples"]) >= 1
    assert "hook" in first["generated_samples"][0]
    assert "caption" in first["generated_samples"][0]
    assert first["generated_samples"][0]["asset_type"] in {"image", "video"}
    assert first["generated_samples"][0]["provider"]
    assert first["generated_samples"][0]["generation_status"] in {"preview_ready", "succeeded", "failed"}
    if first["generated_samples"][0]["generation_status"] == "failed":
        assert first["generated_samples"][0]["asset_url"] == ""
    else:
        assert first["generated_samples"][0]["asset_url"].startswith("http")
    assert "visual_prompt" in first["generated_samples"][0]
    assert "production_spec" in first["generated_samples"][0]


def test_generate_account_proposals_respects_custom_count():
    resp = client.post(
        "/api/v1/workspaces/ws_review/agent/account-proposals:generate",
        params={"count": 5},
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["total"] == 5
    assert len(payload["items"]) == 5


def test_list_account_proposals_returns_summary_rows_without_generated_samples():
    workspace_id = f"ws_summary_{uuid4().hex[:8]}"
    generate_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals:generate",
        params={"count": 1},
    )
    assert generate_resp.status_code == 200

    list_resp = client.get(f"/api/v1/workspaces/{workspace_id}/agent/account-proposals")
    assert list_resp.status_code == 200
    item = list_resp.json()["items"][0]
    assert item["generated_samples"] == []


def test_get_account_proposal_returns_generated_samples_for_detail_view():
    workspace_id = f"ws_detail_{uuid4().hex[:8]}"
    generate_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals:generate",
        params={"count": 1},
    )
    assert generate_resp.status_code == 200
    proposal_id = generate_resp.json()["items"][0]["proposal_id"]

    detail_resp = client.get(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals/{proposal_id}"
    )
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert len(detail["generated_samples"]) >= 1
    assert "hook" in detail["generated_samples"][0]


def test_generate_account_proposals_rejects_invalid_count():
    resp = client.post(
        "/api/v1/workspaces/ws_review/agent/account-proposals:generate",
        params={"count": 0},
    )
    assert resp.status_code == 422


def test_archive_proposal_marks_archived_and_prevents_regeneration_of_same_signature():
    workspace_id = f"ws_archive_{uuid4().hex[:8]}"
    generate_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals:generate",
        params={"count": 3},
    )
    assert generate_resp.status_code == 200
    generated = generate_resp.json()["items"]
    archived_candidate = generated[0]

    archive_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals/{archived_candidate['proposal_id']}/archive"
    )
    assert archive_resp.status_code == 200
    archived = archive_resp.json()
    assert archived["status"] == "archived"

    next_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals:generate",
        params={"count": 10},
    )
    assert next_resp.status_code == 200
    next_items = next_resp.json()["items"]

    archived_handle = archived_candidate["suggested_handle"].lower()
    assert all(item["suggested_handle"].lower() != archived_handle for item in next_items)


def test_list_archived_and_unarchive_proposals():
    workspace_id = f"ws_unarchive_{uuid4().hex[:8]}"
    generate_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals:generate",
        params={"count": 2},
    )
    assert generate_resp.status_code == 200
    proposal_id = generate_resp.json()["items"][0]["proposal_id"]

    archive_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals/{proposal_id}/archive"
    )
    assert archive_resp.status_code == 200

    list_archived = client.get(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals",
        params={"status": "archived"},
    )
    assert list_archived.status_code == 200
    archived_items = list_archived.json()["items"]
    assert any(item["proposal_id"] == proposal_id for item in archived_items)

    unarchive_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals/{proposal_id}/unarchive"
    )
    assert unarchive_resp.status_code == 200
    assert unarchive_resp.json()["status"] == "proposed"

    list_archived_after = client.get(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals",
        params={"status": "archived"},
    )
    assert list_archived_after.status_code == 200
    assert all(item["proposal_id"] != proposal_id for item in list_archived_after.json()["items"])


def test_approve_proposal_marks_it_approved_and_lists_it():
    workspace_id = f"ws_approve_{uuid4().hex[:8]}"
    generate_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals:generate",
        params={"count": 1},
    )
    assert generate_resp.status_code == 200
    proposal_id = generate_resp.json()["items"][0]["proposal_id"]

    approve_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals/{proposal_id}/approve"
    )
    assert approve_resp.status_code == 200
    approved = approve_resp.json()
    assert approved["status"] == "approved"
    assert approved["created_at"]

    approved_list = client.get(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals",
        params={"status": "approved"},
    )
    assert approved_list.status_code == 200
    approved_items = approved_list.json()["items"]
    assert any(item["proposal_id"] == proposal_id for item in approved_items)


def test_generate_proposals_includes_provider_error_when_provider_fails(monkeypatch):
    from app.services.media_provider_adapter import MediaProviderAdapter

    def raise_replicate_http_error(self, *, asset_type: str, prompt: str):
        raise HTTPError(
            url="https://api.replicate.com/v1/predictions",
            code=402,
            msg="Payment Required",
            hdrs=None,
            fp=None,
        )

    monkeypatch.setattr(MediaProviderAdapter, "_generate_with_replicate", raise_replicate_http_error)
    monkeypatch.setenv("MEDIA_GENERATION_MODE", "replicate")
    monkeypatch.setenv("REPLICATE_API_TOKEN", "token")
    monkeypatch.setenv("REPLICATE_IMAGE_MODEL_VERSION", "openai/gpt-image-2")
    monkeypatch.setenv("REPLICATE_VIDEO_MODEL_VERSION", "prunaai/p-video")

    resp = client.post(
        f"/api/v1/workspaces/ws_provider_error_{uuid4().hex[:8]}/agent/account-proposals:generate",
        params={"count": 1},
    )
    assert resp.status_code == 200
    payload = resp.json()
    sample = payload["items"][0]["generated_samples"][0]
    assert sample["provider"] == "replicate"
    assert sample["generation_status"] == "failed"
    assert sample["asset_url"] == ""
    assert sample["provider_error"].startswith("Replicate HTTP 402")


def test_auto_mode_billing_error_does_not_use_seeded_assets(monkeypatch):
    from app.services.media_provider_adapter import MediaProviderAdapter

    def raise_replicate_http_error(self, *, asset_type: str, prompt: str):
        raise HTTPError(
            url="https://api.replicate.com/v1/predictions",
            code=402,
            msg="Payment Required",
            hdrs=None,
            fp=None,
        )

    monkeypatch.setattr(MediaProviderAdapter, "_generate_with_replicate", raise_replicate_http_error)
    monkeypatch.setenv("MEDIA_GENERATION_MODE", "auto")
    monkeypatch.setenv("REPLICATE_API_TOKEN", "token")
    monkeypatch.setenv("REPLICATE_IMAGE_MODEL_VERSION", "openai/gpt-image-2")
    monkeypatch.setenv("REPLICATE_VIDEO_MODEL_VERSION", "prunaai/p-video")

    resp = client.post(
        f"/api/v1/workspaces/ws_auto_billing_{uuid4().hex[:8]}/agent/account-proposals:generate",
        params={"count": 1},
    )
    assert resp.status_code == 200
    sample = resp.json()["items"][0]["generated_samples"][0]
    assert sample["provider"] == "replicate"
    assert sample["generation_status"] == "failed"
    assert sample["asset_url"] == ""
    assert sample["provider_error"].startswith("Replicate HTTP 402")


def test_generated_samples_are_topic_aligned_and_stable_over_time():
    workspace_id = f"ws_continuity_{uuid4().hex[:8]}"
    first_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals:generate",
        params={"count": 1},
    )
    assert first_resp.status_code == 200
    first_item = first_resp.json()["items"][0]
    first_sample = first_item["generated_samples"][0]

    detail_resp = client.get(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals/{first_item['proposal_id']}"
    )
    assert detail_resp.status_code == 200
    detail_item = detail_resp.json()
    second_sample = detail_item["generated_samples"][0]

    assert first_item["primary_niche"] in first_sample["visual_prompt"]
    assert first_item["voice"] in first_sample["visual_prompt"]
    assert first_sample["continuity_key"]
    assert len(first_sample["recurring_characters"]) == 2
    assert "repeatable" in first_sample["theme_message"].lower()

    assert first_sample["continuity_key"] == second_sample["continuity_key"]
    assert first_sample["recurring_characters"] == second_sample["recurring_characters"]
    assert first_sample["theme_message"] == second_sample["theme_message"]
    assert first_sample["visual_motif"] == second_sample["visual_motif"]


def test_media_prediction_status_endpoint(monkeypatch):
    from app.api import routes

    def fake_poll_prediction(*, prediction_url: str):
        assert prediction_url.endswith("predictions/abc123")
        return {
            "provider": "replicate",
            "generation_status": "succeeded",
            "asset_url": "https://replicate.delivery/example.mp4",
            "provider_error": "",
        }

    monkeypatch.setattr(routes.media_provider_adapter, "poll_prediction", fake_poll_prediction)

    resp = client.get(
        "/api/v1/media/predictions/status",
        params={"prediction_url": "https://api.replicate.com/v1/predictions/abc123"},
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["provider"] == "replicate"
    assert payload["generation_status"] == "succeeded"
    assert payload["asset_url"].startswith("https://replicate.delivery/")


def test_media_prediction_status_endpoint_is_disabled_by_default(monkeypatch):
    from app.api import routes

    monkeypatch.setattr(routes.media_provider_adapter, "allow_prediction_polling", False)

    resp = client.get(
        "/api/v1/media/predictions/status",
        params={"prediction_url": "https://api.replicate.com/v1/predictions/abc123"},
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["provider"] == "replicate"
    assert payload["generation_status"] == "failed"
    assert payload["provider_error"].startswith("Prediction polling is disabled")


def test_detail_route_reuses_generate_time_samples_without_regeneration(monkeypatch):
    from app.api import routes

    workspace_id = f"ws_cache_{uuid4().hex[:8]}"
    generate_resp = client.post(
        f"/api/v1/workspaces/{workspace_id}/agent/account-proposals:generate",
        params={"count": 1},
    )
    assert generate_resp.status_code == 200
    proposal = generate_resp.json()["items"][0]
    proposal_id = proposal["proposal_id"]

    def should_not_regenerate(*args, **kwargs):
        raise AssertionError("generated samples should be reused from generate-time cache")

    monkeypatch.setattr(routes.proposal_content_generation_service, "generate_samples", should_not_regenerate)

    detail_resp = client.get(f"/api/v1/workspaces/{workspace_id}/agent/account-proposals/{proposal_id}")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["proposal_id"] == proposal_id
    assert detail["generated_samples"] == proposal["generated_samples"]


def test_generate_short_circuits_additional_replicate_calls_after_hard_stop(monkeypatch):
    from app.services.media_provider_adapter import MediaProviderAdapter

    call_count = {"value": 0}

    def raise_replicate_http_error(self, *, asset_type: str, prompt: str):
        call_count["value"] += 1
        raise HTTPError(
            url="https://api.replicate.com/v1/predictions",
            code=402,
            msg="Payment Required",
            hdrs=None,
            fp=None,
        )

    monkeypatch.setattr(MediaProviderAdapter, "_generate_with_replicate", raise_replicate_http_error)
    monkeypatch.setenv("MEDIA_GENERATION_MODE", "replicate")
    monkeypatch.setenv("REPLICATE_API_TOKEN", "token")
    monkeypatch.setenv("REPLICATE_IMAGE_MODEL_VERSION", "openai/gpt-image-2")
    monkeypatch.setenv("REPLICATE_VIDEO_MODEL_VERSION", "prunaai/p-video")

    resp = client.post(
        f"/api/v1/workspaces/ws_short_circuit_{uuid4().hex[:8]}/agent/account-proposals:generate",
        params={"count": 1},
    )
    assert resp.status_code == 200

    samples = resp.json()["items"][0]["generated_samples"]
    assert len(samples) == 3
    assert call_count["value"] == 1
    assert samples[0]["provider_error"].startswith("Replicate HTTP 402")
    assert samples[0]["rate_limited"] is False
    assert samples[0]["retry_count"] == 0
    assert "Skipped additional Replicate calls" in samples[1]["provider_error"]
    assert "Skipped additional Replicate calls" in samples[2]["provider_error"]
    assert samples[1]["rate_limited"] is False
    assert samples[1]["retry_count"] == 0
    assert samples[2]["rate_limited"] is False
    assert samples[2]["retry_count"] == 0


def test_generate_retries_on_rate_limit_without_short_circuit(monkeypatch):
    from app.api import routes
    from app.services import media_provider_adapter
    from app.services.media_provider_adapter import MediaProviderAdapter

    call_count = {"value": 0}

    def raise_rate_limit_then_fallback(self, *, asset_type: str, prompt: str):
        call_count["value"] += 1
        raise HTTPError(
            url="https://api.replicate.com/v1/predictions",
            code=429,
            msg="Too Many Requests",
            hdrs=None,
            fp=None,
        )

    monkeypatch.setattr(MediaProviderAdapter, "_generate_with_replicate", raise_rate_limit_then_fallback)
    monkeypatch.setattr(media_provider_adapter.time, "sleep", lambda _seconds: None)
    monkeypatch.setenv("MEDIA_GENERATION_MODE", "auto")
    monkeypatch.setenv("REPLICATE_API_TOKEN", "token")
    monkeypatch.setenv("REPLICATE_IMAGE_MODEL_VERSION", "openai/gpt-image-2")
    monkeypatch.setenv("REPLICATE_VIDEO_MODEL_VERSION", "prunaai/p-video")
    monkeypatch.setattr(routes.proposal_content_generation_service.media_provider, "replicate_rate_limit_max_retries", 1)

    resp = client.post(
        f"/api/v1/workspaces/ws_rate_limit_{uuid4().hex[:8]}/agent/account-proposals:generate",
        params={"count": 1},
    )
    assert resp.status_code == 200

    samples = resp.json()["items"][0]["generated_samples"]
    assert len(samples) == 3
    # 3 samples x (1 initial attempt + 1 retry)
    assert call_count["value"] == 6
    assert all(sample["provider"] in {"runway-sim", "midjourney-sim"} for sample in samples)
    assert all(sample["generation_status"] == "preview_ready" for sample in samples)
    assert all(sample["provider_error"].startswith("Replicate HTTP 429") for sample in samples)
    assert all(sample["rate_limited"] is True for sample in samples)
    assert all(sample["retry_count"] == 1 for sample in samples)
