# API Contract Draft (v1)

Base path: `/api/v1`
Auth: JWT bearer token
Primary tenant scope: `workspace_id`

## Conventions

- All list endpoints support `page`, `page_size`, and `sort`.
- All write endpoints return `request_id` and resource payload.
- All timestamps are ISO-8601 UTC.
- All ids are UUID strings unless noted.

## Auth

### `POST /auth/login`

Request:

```json
{
  "email": "owner@company.com",
  "password": "***"
}
```

Response:

```json
{
  "access_token": "jwt",
  "refresh_token": "jwt",
  "expires_in": 3600,
  "user": {
    "id": "usr_123",
    "workspace_id": "ws_123",
    "role": "owner"
  }
}
```

## Accounts

### `GET /accounts`

Response:

```json
{
  "items": [
    {
      "id": "acc_1",
      "workspace_id": "ws_1",
      "platform": "instagram",
      "handle": "example_handle",
      "status": "active",
      "publishing_mode": "manual_approval",
      "created_at": "2026-05-03T10:00:00Z"
    }
  ],
  "page": 1,
  "page_size": 25,
  "total": 1
}
```

### `POST /accounts`

Request:

```json
{
  "platform": "instagram",
  "handle": "example_handle",
  "publishing_mode": "manual_approval",
  "brand_profile": {
    "voice": "light, practical",
    "visual_style": "clean cinematic",
    "banned_topics": ["controversial politics", "misleading claims"]
  }
}
```

### `PATCH /accounts/{account_id}`

Request:

```json
{
  "publishing_mode": "manual_approval",
  "is_enabled": true
}
```

## Niche Planning

### `POST /accounts/{account_id}/niche-plan:generate`

Generates recommended top 10 niches for the next cycle.

Request:

```json
{
  "planning_date": "2026-05-04",
  "candidate_niches": [],
  "max_niches": 10
}
```

Response:

```json
{
  "plan_id": "np_1",
  "status": "pending_approval",
  "recommended_niches": [
    {
      "name": "AI Tools & Productivity",
      "score": 0.86,
      "reasons": ["high trend velocity", "account fit"]
    }
  ]
}
```

### `POST /niche-plans/{plan_id}/approve`

Request:

```json
{
  "approved_niches": ["AI Tools & Productivity", "Fitness & Body Transformation"],
  "notes": "Proceed"
}
```

### `POST /niche-plans/{plan_id}/reject`

Request:

```json
{
  "reason": "too broad",
  "notes": "Focus on finance and AI only"
}
```

## Draft Generation and Queue

### `POST /accounts/{account_id}/drafts:generate`

Request:

```json
{
  "plan_id": "np_1",
  "posts_per_niche": 2,
  "formats": ["reel", "carousel"]
}
```

Response:

```json
{
  "job_id": "job_123",
  "status": "queued"
}
```

### `GET /accounts/{account_id}/drafts`

Query params:

- `status` in `pending_approval|approved|rejected|scheduled`
- `niche`

Response (trimmed):

```json
{
  "items": [
    {
      "id": "dr_1",
      "account_id": "acc_1",
      "niche": "AI Tools & Productivity",
      "format": "reel",
      "hook": "3 AI workflows to save 10 hours this week",
      "caption_variants": ["..."],
      "media_variants": [
        {"id": "mv_1", "url": "https://...", "quality_score": 0.91}
      ],
      "compliance": {
        "status": "pass",
        "flags": []
      },
      "status": "pending_approval"
    }
  ]
}
```

### `POST /drafts/{draft_id}/approve`

Request:

```json
{
  "selected_media_variant_id": "mv_1",
  "selected_caption_index": 0,
  "schedule_at": "2026-05-04T18:00:00Z"
}
```

### `POST /drafts/{draft_id}/edit`

Request:

```json
{
  "hook": "New hook text",
  "caption": "Updated caption",
  "hashtags": ["aiproductivity", "reels"]
}
```

### `POST /drafts/{draft_id}/reject`

Request:

```json
{
  "reason": "off-brand",
  "notes": "tone too aggressive"
}
```

## Calendar and Publishing

### `GET /accounts/{account_id}/calendar`

Response:

```json
{
  "items": [
    {
      "post_run_id": "pr_1",
      "draft_id": "dr_1",
      "scheduled_at": "2026-05-04T18:00:00Z",
      "status": "scheduled"
    }
  ]
}
```

### `POST /post-runs/{post_run_id}/publish-now`

Response:

```json
{
  "post_run_id": "pr_1",
  "status": "publishing"
}
```

## Validation and Metrics

### `GET /accounts/{account_id}/validations`

Query params:

- `window` in `6h|24h`
- `label` in `winner|neutral|underperformer`

Response:

```json
{
  "items": [
    {
      "post_run_id": "pr_1",
      "window": "6h",
      "engagement_score": 0.77,
      "label": "winner",
      "metrics": {
        "reach": 8421,
        "saves": 481,
        "shares": 291,
        "watch_through": 0.42,
        "comment_quality": 0.71,
        "like_velocity": 1.24
      }
    }
  ]
}
```

### `POST /post-runs/{post_run_id}/validate`

Manual trigger for checkpoint evaluation.

Request:

```json
{
  "window": "6h"
}
```

## Experiments

### `POST /accounts/{account_id}/experiments`

Request:

```json
{
  "name": "Hook style test",
  "variable": "hook_style",
  "variants": ["question", "contrarian"],
  "niche": "AI Tools & Productivity",
  "min_sample_size": 20
}
```

### `GET /accounts/{account_id}/experiments`

Response includes confidence and recommendation.

## Insights

### `GET /accounts/{account_id}/insights/summary`

Response:

```json
{
  "period": "last_30_days",
  "engagement_score_trend": [0.62, 0.65, 0.69, 0.72],
  "top_niches": [
    {"name": "AI Tools & Productivity", "avg_score": 0.79}
  ],
  "top_templates": [
    {"template_id": "tpl_1", "win_rate": 0.61}
  ]
}
```

## Errors

```json
{
  "error": {
    "code": "COMPLIANCE_BLOCKED",
    "message": "Draft violates brand safety policy",
    "details": {"flags": ["misleading_claim"]}
  },
  "request_id": "req_123"
}
```
