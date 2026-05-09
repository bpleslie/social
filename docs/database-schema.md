# Database Schema Draft (PostgreSQL)

## Notes

- Multi-account support is first-class.
- All tenant data scoped by `workspace_id` and/or `account_id`.
- `created_at`, `updated_at` should exist on all mutable tables.

## Enumerations

- `platform_type`: `instagram`
- `publishing_mode`: `manual_approval`, `full_autonomous`
- `draft_status`: `pending_approval`, `approved`, `rejected`, `scheduled`, `published`, `failed`
- `validation_window`: `6h`, `24h`
- `validation_label`: `winner`, `neutral`, `underperformer`
- `job_status`: `queued`, `running`, `succeeded`, `failed`, `dead_letter`

## Core Tables

### `workspaces`

- `id` uuid pk
- `name` text not null
- `timezone` text not null default `UTC`
- `created_at` timestamptz not null

### `users`

- `id` uuid pk
- `workspace_id` uuid fk -> `workspaces.id`
- `email` text unique not null
- `password_hash` text not null
- `role` text not null (`owner|editor|approver|analyst`)
- `created_at` timestamptz not null

Index:

- `(workspace_id, role)`

### `accounts`

- `id` uuid pk
- `workspace_id` uuid fk -> `workspaces.id`
- `platform` platform_type not null
- `handle` text not null
- `status` text not null default `active`
- `publishing_mode` publishing_mode not null default `manual_approval`
- `is_enabled` boolean not null default true
- `created_at` timestamptz not null

Unique:

- `(workspace_id, platform, handle)`

### `account_credentials`

- `id` uuid pk
- `account_id` uuid fk -> `accounts.id`
- `credential_ref` text not null (pointer to secrets manager)
- `last_validated_at` timestamptz
- `is_valid` boolean not null default false

### `brand_profiles`

- `id` uuid pk
- `account_id` uuid fk -> `accounts.id`
- `voice` text not null
- `visual_style` text not null
- `banned_topics` jsonb not null default `[]`
- `banned_terms` jsonb not null default `[]`
- `cta_preferences` jsonb not null default `[]`

### `niches`

- `id` uuid pk
- `name` text unique not null
- `description` text
- `safety_level` text not null default `light`

### `niche_plans`

- `id` uuid pk
- `account_id` uuid fk -> `accounts.id`
- `planning_date` date not null
- `status` text not null (`pending_approval|approved|rejected`)
- `recommended_niches` jsonb not null
- `approved_niches` jsonb
- `approved_by` uuid fk -> `users.id`
- `approved_at` timestamptz

Index:

- `(account_id, planning_date)`

### `content_concepts`

- `id` uuid pk
- `account_id` uuid fk -> `accounts.id`
- `niche_id` uuid fk -> `niches.id`
- `hook` text not null
- `payoff` text not null
- `format` text not null (`reel|carousel`)
- `cta` text not null
- `generation_prompt` text
- `concept_score` numeric(8,4)

Index:

- `(account_id, niche_id, format)`

### `drafts`

- `id` uuid pk
- `account_id` uuid fk -> `accounts.id`
- `concept_id` uuid fk -> `content_concepts.id`
- `status` draft_status not null default `pending_approval`
- `compliance_status` text not null (`pass|fail|review`)
- `compliance_flags` jsonb not null default `[]`
- `selected_media_variant_id` uuid
- `selected_caption_index` int
- `scheduled_at` timestamptz
- `approved_by` uuid fk -> `users.id`
- `approved_at` timestamptz

Index:

- `(account_id, status, scheduled_at)`

### `media_variants`

- `id` uuid pk
- `draft_id` uuid fk -> `drafts.id`
- `asset_url` text not null
- `asset_type` text not null (`image|video`)
- `duration_seconds` int
- `quality_score` numeric(8,4)
- `provider` text not null

Index:

- `(draft_id, quality_score desc)`

### `caption_variants`

- `id` uuid pk
- `draft_id` uuid fk -> `drafts.id`
- `variant_index` int not null
- `caption_text` text not null
- `hashtags` jsonb not null

Unique:

- `(draft_id, variant_index)`

### `post_runs`

- `id` uuid pk
- `account_id` uuid fk -> `accounts.id`
- `draft_id` uuid fk -> `drafts.id`
- `platform_post_id` text
- `scheduled_at` timestamptz not null
- `published_at` timestamptz
- `status` text not null (`scheduled|publishing|published|failed`)
- `error_message` text

Index:

- `(account_id, status, scheduled_at)`

### `post_metrics`

- `id` uuid pk
- `post_run_id` uuid fk -> `post_runs.id`
- `collected_at` timestamptz not null
- `reach` int not null default 0
- `impressions` int not null default 0
- `saves` int not null default 0
- `shares` int not null default 0
- `comments` int not null default 0
- `likes` int not null default 0
- `video_starts` int not null default 0
- `video_completions` int not null default 0
- `profile_actions` int not null default 0

Index:

- `(post_run_id, collected_at)`

### `post_validations`

- `id` uuid pk
- `post_run_id` uuid fk -> `post_runs.id`
- `window` validation_window not null
- `engagement_score` numeric(8,4) not null
- `label` validation_label not null
- `computed_at` timestamptz not null
- `feature_snapshot` jsonb not null

Unique:

- `(post_run_id, window)`

Index:

- `(label, computed_at)`

### `experiments`

- `id` uuid pk
- `account_id` uuid fk -> `accounts.id`
- `name` text not null
- `variable` text not null
- `niche_id` uuid fk -> `niches.id`
- `variants` jsonb not null
- `min_sample_size` int not null
- `status` text not null (`active|completed|paused`)
- `started_at` timestamptz not null
- `ended_at` timestamptz

### `experiment_observations`

- `id` uuid pk
- `experiment_id` uuid fk -> `experiments.id`
- `variant` text not null
- `post_run_id` uuid fk -> `post_runs.id`
- `engagement_score_24h` numeric(8,4)

Index:

- `(experiment_id, variant)`

### `optimizer_recommendations`

- `id` uuid pk
- `account_id` uuid fk -> `accounts.id`
- `effective_date` date not null
- `niche_weights` jsonb not null
- `format_weights` jsonb not null
- `hook_weights` jsonb not null
- `notes` text

Unique:

- `(account_id, effective_date)`

### `job_runs`

- `id` uuid pk
- `account_id` uuid fk -> `accounts.id`
- `job_type` text not null
- `status` job_status not null
- `payload` jsonb not null
- `result` jsonb
- `attempt` int not null default 1
- `started_at` timestamptz
- `finished_at` timestamptz

Index:

- `(account_id, job_type, status, started_at)`

### `audit_events`

- `id` uuid pk
- `workspace_id` uuid fk -> `workspaces.id`
- `account_id` uuid fk -> `accounts.id`
- `actor_user_id` uuid fk -> `users.id`
- `action` text not null
- `entity_type` text not null
- `entity_id` uuid
- `metadata` jsonb not null default `{}`
- `created_at` timestamptz not null

Index:

- `(workspace_id, created_at desc)`
- `(account_id, created_at desc)`

## Views (Recommended)

### `v_account_engagement_trend`

Aggregates daily average engagement score by account.

### `v_niche_performance`

Aggregates p50, p75 engagement scores and win rates by account+niche.

### `v_template_leaderboard`

Ranks hook+format templates by 24h win rate and sample size.

## Retention and Partitioning

- Partition `post_metrics`, `post_validations`, `audit_events` by month for scale.
- Keep raw metrics 18 months; keep aggregates indefinitely.
