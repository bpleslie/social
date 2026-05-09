# Instagram Multi-Account Agent Architecture Plan

## Scope and Constraints

- Platform start: Instagram.
- Operating model: Multi-account from day one.
- Primary objective: Engagement optimization (not geography-specific).
- Content policy: Light, non-spammy, non-controversial, no deceptive claims.
- Workflow control: Human approval for every post at launch, with a feature flag to allow full autonomy later.
- Interface: Web dashboard for planning, approvals, monitoring, and optimization.

## Platform Reality and Compliance

- Instagram account creation is not provided as a general public API workflow.
- Account onboarding should be a guided manual workflow captured in the dashboard.
- Publishing and analytics should use approved interfaces and API rate limits.

## System Objectives

1. Generate high-quality AI image and short-form video posts at scale across multiple accounts.
2. Improve engagement over time using validation checkpoints and experiment-driven learning.
3. Maintain strict quality and brand safety through policy filters and review gates.
4. Provide full operational visibility via a web dashboard.

## High-Level Architecture

1. Dashboard Layer
2. API Layer (control plane)
3. Agent Orchestration Layer
4. Content Generation Layer
5. Validation and Optimization Layer
6. Data Layer
7. Platform Integration Layer

## Multi-Account Tenancy Model

- Tenant entity: `Workspace` (your organization).
- Child entity: `Account` (each Instagram profile).
- All planning, experiments, and metrics are scoped by account.
- Shared strategy assets can be reused across accounts, with account-specific overrides.

### Core Entities

- `Workspace`: org settings, user roles.
- `Account`: platform credentials, posting constraints, risk level.
- `BrandProfile`: voice, banned topics, visual style, CTA preferences.
- `Niche`: canonical niche definition with engagement priors.
- `ContentConcept`: hook, angle, format, intent.
- `PostDraft`: media candidates, captions, hashtags, compliance status.
- `PostRun`: publish metadata and checkpoint states.
- `PostMetrics`: engagement signals by time window.
- `Experiment`: A/B configuration and outcomes.

## Agent Topology

- `OrchestratorAgent`
- `NicheSelectionAgent`
- `TrendSignalAgent`
- `ConceptAgent`
- `MediaGenerationAgent`
- `CaptionAgent`
- `ComplianceAgent`
- `SchedulerAgent`
- `ValidationAgent`
- `OptimizerAgent`

## Agent Responsibilities

### OrchestratorAgent

- Runs daily planning cycles per account.
- Ensures idempotent execution and retry behavior.
- Sends output to approval queue.

### NicheSelectionAgent

- Selects top 10 niches dynamically each cycle.
- Uses prior engagement performance and trend velocity.
- Requires explicit user approval before generation starts.

### TrendSignalAgent

- Collects trend signals from approved sources.
- Produces normalized trend scores with confidence levels.

### ConceptAgent

- Produces concept variants per niche and format.
- Emphasizes strong first-second hooks and value payoff.

### MediaGenerationAgent

- Generates image and video variants.
- Enforces vertical output specs and quality thresholds.

### CaptionAgent

- Produces caption variants, CTA variants, and hashtag sets.
- Avoids spam patterns and excessive hashtags.

### ComplianceAgent

- Rejects content flagged as scammy, spammy, controversial, or misleading.
- Applies brand-specific banned terms and claims rules.

### SchedulerAgent

- Recommends posting windows by account and historical engagement patterns.
- Adapts cadence based on recent results.

### ValidationAgent

- Runs performance checks at 6h and 24h.
- Produces post quality labels: `winner`, `neutral`, `underperformer`.

### OptimizerAgent

- Updates niche, hook, format, and CTA weights.
- Creates next-cycle recommendations and experiment queue.

## Engagement Validation Design

### Checkpoints

- Primary: 6 hours after posting.
- Secondary: 24 hours after posting.

### Metrics Captured

- Reach
- Impressions
- Saves
- Shares
- Comments
- Like velocity
- View-through rate (video)
- Profile actions (if available)

### Normalized Engagement Score

`engagement_score = 0.30*save_rate + 0.25*share_rate + 0.20*watch_through + 0.15*comment_quality + 0.10*like_velocity`

- `save_rate = saves / reach`
- `share_rate = shares / reach`
- `watch_through = completed_views / starts`
- `comment_quality` is a filtered quality signal (non-spam comments)
- `like_velocity` is likes per hour normalized by account baseline

### Outcome Labels

- `winner`: score >= account p75 baseline at checkpoint
- `neutral`: p40 <= score < p75
- `underperformer`: score < p40

### Optimization Actions

- Winners: promote template, increase niche allocation, reuse hook style.
- Neutral: keep in rotation with one revised variant.
- Underperformers: pause after 3 failures of same template family.

## Experimentation Framework

- A/B one variable at a time per experiment cell.
- Test axes:
  - Hook style
  - CTA phrasing
  - Video pacing
  - Cover frame style
  - Hashtag set strategy
- Minimum sample per cell before decisioning.
- Auto-generate experiment report after 24h window.

## Suggested Posting Baseline (Engagement-First)

Per account initial recommendation:

- 1 to 2 Reels per day
- 1 carousel every 2 to 3 days
- Daily stories for recirculation and audience warming

Adaptive rule:

- Increase frequency only when quality and validation pass rates remain healthy.
- Reduce frequency if quality score or validation pass rate drops.

## Web Dashboard Plan

## Roles

- `Owner`
- `Editor`
- `Approver`
- `Analyst`

## Pages

1. Accounts
- Account list, status, credential health, posting mode.

2. Niche Planner
- Top 10 niche recommendations per account.
- Manual approve/reject for proposed niche slate.

3. Draft Queue
- Generated drafts with media preview, caption variants, compliance notes.
- Actions: approve, edit, reject, request regenerate.

4. Calendar
- Scheduled posts and slot optimization controls.

5. Validation
- 6h and 24h checkpoint views.
- Winner/neutral/underperformer labels and reasons.

6. Experiments
- Active and completed A/B tests, confidence, recommendations.

7. Insights
- Account and niche trends over time.
- Template leaderboard and decay alerts.

## Data and Storage

- Relational DB for control plane entities and analytics aggregates.
- Object storage for media assets and generated variants.
- Event log for auditability of approval and optimization decisions.

## Job Scheduling

- `daily_planning_job` per account
- `generation_job` per approved niche slate
- `approval_poll_job` for queue state transitions
- `publish_job` for scheduled posts
- `validation_6h_job`
- `validation_24h_job`
- `nightly_optimizer_job`

## Reliability and Guardrails

- Idempotency keys for all jobs.
- Provider-level circuit breakers and retries.
- Dead-letter queue for failed post runs.
- Hard stops on policy/compliance failures.
- Duplicate-content detection before publish.

## Security

- Encrypted secrets storage.
- RBAC per workspace/account.
- Audit trail for all manual actions.

## Implementation Phases

1. Phase 0: Foundation
- Multi-account data model, auth, account onboarding workflow.

2. Phase 1: Assisted Automation
- Full generation pipeline with mandatory human approvals.
- Dashboard pages: Accounts, Niche Planner, Draft Queue, Calendar.

3. Phase 2: Validation and Learning
- 6h and 24h validation checkpoints.
- Optimization engine and experiment manager.

4. Phase 3: Optional Autonomy
- Feature flag for autonomous publishing on low-risk/high-confidence content.
- Dashboard override and rollback controls.

## Acceptance Criteria

1. Supports N accounts with isolated planning and analytics.
2. Every published post has approval trace at launch mode.
3. Validation runs at 6h and 24h for >= 95% of posts.
4. Engagement score trends are visible by account, niche, and template.
5. Optimizer recommendations update next-day planning automatically.
6. Compliance blocks disallowed content before scheduling.

## Immediate Next Deliverables (Before Coding Full Stack)

1. API contract draft (accounts, drafts, approvals, validations, insights).
2. Database schema draft.
3. Wireframe spec for dashboard pages.
4. Agent interface definitions and job payload schemas.
