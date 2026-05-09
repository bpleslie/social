# Agent Interfaces and Job Payload Schemas

## Interface Style

All agents expose:

- `run(input) -> output`
- deterministic, side-effect free where possible
- external IO delegated to service adapters

## Shared Envelope

```json
{
  "request_id": "req_uuid",
  "workspace_id": "ws_uuid",
  "account_id": "acc_uuid",
  "timestamp": "2026-05-03T12:00:00Z",
  "payload": {}
}
```

## Agent Contracts

## 1. NicheSelectionAgent

Input payload:

```json
{
  "planning_date": "2026-05-04",
  "candidate_niches": ["AI Tools & Productivity", "Personal Finance"],
  "historical_scores": {
    "AI Tools & Productivity": 0.78
  },
  "max_niches": 10
}
```

Output payload:

```json
{
  "recommended_niches": [
    {
      "name": "AI Tools & Productivity",
      "score": 0.86,
      "factors": {
        "trend_velocity": 0.89,
        "historical_fit": 0.83,
        "safety_score": 0.92
      }
    }
  ]
}
```

## 2. TrendSignalAgent

Input:

```json
{
  "niches": ["AI Tools & Productivity"],
  "lookback_days": 7
}
```

Output:

```json
{
  "signals": [
    {
      "niche": "AI Tools & Productivity",
      "topic": "automation workflows",
      "velocity": 0.81,
      "confidence": 0.77
    }
  ]
}
```

## 3. ConceptAgent

Input:

```json
{
  "niche": "AI Tools & Productivity",
  "trend_signals": [],
  "formats": ["reel", "carousel"],
  "variants_per_niche": 4
}
```

Output:

```json
{
  "concepts": [
    {
      "concept_id": "cc_1",
      "hook": "3 AI systems to save 10 hours this week",
      "payoff": "step-by-step implementation",
      "format": "reel",
      "cta": "save this for later",
      "score": 0.79
    }
  ]
}
```

## 4. MediaGenerationAgent

Input:

```json
{
  "concept_id": "cc_1",
  "format": "reel",
  "style": "clean cinematic",
  "variant_count": 3
}
```

Output:

```json
{
  "media_variants": [
    {
      "variant_id": "mv_1",
      "asset_url": "s3://bucket/path.mp4",
      "asset_type": "video",
      "quality_score": 0.91,
      "provider": "runway"
    }
  ]
}
```

## 5. CaptionAgent

Input:

```json
{
  "concept_id": "cc_1",
  "voice": "light practical",
  "cta_preferences": ["save this", "share with a friend"],
  "variant_count": 3
}
```

Output:

```json
{
  "caption_variants": [
    {
      "variant_index": 0,
      "caption": "...",
      "hashtags": ["aiproductivity", "reels"]
    }
  ]
}
```

## 6. ComplianceAgent

Input:

```json
{
  "hook": "...",
  "caption": "...",
  "hashtags": [],
  "banned_topics": ["spam", "controversial"],
  "banned_terms": ["guaranteed", "overnight"]
}
```

Output:

```json
{
  "status": "pass",
  "flags": [],
  "severity": "none"
}
```

## 7. SchedulerAgent

Input:

```json
{
  "account_id": "acc_1",
  "draft_ids": ["dr_1", "dr_2"],
  "cadence_policy": {
    "reels_per_day": 2,
    "carousels_per_3_days": 1
  }
}
```

Output:

```json
{
  "schedule": [
    {
      "draft_id": "dr_1",
      "scheduled_at": "2026-05-04T18:00:00Z"
    }
  ]
}
```

## 8. ValidationAgent

Input:

```json
{
  "post_run_id": "pr_1",
  "window": "6h",
  "metrics": {
    "reach": 8400,
    "saves": 480,
    "shares": 290,
    "video_starts": 6000,
    "video_completions": 2550,
    "likes": 1100,
    "comments": 140
  },
  "baseline": {
    "p40": 0.52,
    "p75": 0.71,
    "avg_like_velocity": 0.98
  }
}
```

Output:

```json
{
  "engagement_score": 0.77,
  "label": "winner",
  "driver_breakdown": {
    "save_rate": 0.057,
    "share_rate": 0.034,
    "watch_through": 0.425,
    "comment_quality": 0.71,
    "like_velocity": 1.24
  }
}
```

## 9. OptimizerAgent

Input:

```json
{
  "window": "24h",
  "validation_rows": [],
  "current_weights": {
    "niches": {},
    "formats": {},
    "hook_styles": {}
  }
}
```

Output:

```json
{
  "niche_weights": {
    "AI Tools & Productivity": 1.18,
    "Personal Finance": 1.03
  },
  "format_weights": {
    "reel": 1.12,
    "carousel": 0.96
  },
  "hook_style_weights": {
    "list": 1.1,
    "question": 0.97
  },
  "actions": [
    "increase reel volume by 10%",
    "launch hook_style experiment in finance"
  ]
}
```

## Job Types and Payloads

## `daily_planning_job`

```json
{
  "job_type": "daily_planning_job",
  "workspace_id": "ws_1",
  "account_id": "acc_1",
  "planning_date": "2026-05-04"
}
```

Produces `niche_plan` rows and sends approval request.

## `generation_job`

```json
{
  "job_type": "generation_job",
  "workspace_id": "ws_1",
  "account_id": "acc_1",
  "plan_id": "np_1",
  "posts_per_niche": 2
}
```

Produces concepts, media variants, captions, and draft rows.

## `publish_job`

```json
{
  "job_type": "publish_job",
  "workspace_id": "ws_1",
  "account_id": "acc_1",
  "post_run_id": "pr_1"
}
```

Publishes scheduled approved post.

## `validation_6h_job`

```json
{
  "job_type": "validation_6h_job",
  "workspace_id": "ws_1",
  "account_id": "acc_1",
  "post_run_id": "pr_1"
}
```

Computes 6h engagement score and label.

## `validation_24h_job`

```json
{
  "job_type": "validation_24h_job",
  "workspace_id": "ws_1",
  "account_id": "acc_1",
  "post_run_id": "pr_1"
}
```

Computes 24h score and final training label.

## `nightly_optimizer_job`

```json
{
  "job_type": "nightly_optimizer_job",
  "workspace_id": "ws_1",
  "account_id": "acc_1",
  "effective_date": "2026-05-05"
}
```

Updates recommendation tables for the next day.

## Failure and Retry Contract

Job run output should include:

```json
{
  "status": "failed",
  "error_code": "PROVIDER_TIMEOUT",
  "retryable": true,
  "attempt": 2,
  "max_attempts": 5,
  "next_retry_at": "2026-05-03T12:25:00Z"
}
```

Dead-letter policy:

- Non-retryable compliance failures -> no retry.
- Retryable provider/network failures -> exponential backoff.
- Exceed max attempts -> dead-letter and alert in dashboard.
