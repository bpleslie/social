# Dashboard Wireframe Spec (Web)

Frontend target: Next.js + TypeScript + Tailwind
Design objective: operational clarity for multi-account content teams

## Global Layout

- Top bar: workspace switcher, search, notifications, user profile.
- Left nav:
  - Overview
  - Accounts
  - Niche Planner
  - Draft Queue
  - Calendar
  - Validation
  - Experiments
  - Insights
  - Settings
- Main panel: page content.
- Right utility drawer (optional): activity feed, run logs, quick filters.

## 1. Overview Page

Purpose: fast status of all accounts and pipeline health.

Sections:

- KPI cards:
  - Active accounts
  - Pending approvals
  - 6h validation win rate
  - 24h validation win rate
- Account performance table:
  - Account handle
  - Last post status
  - 7-day engagement trend
  - Top niche
- Alerts panel:
  - Failed publish jobs
  - Compliance spikes
  - Underperforming streaks

Primary actions:

- `Go to approvals`
- `Open account`

## 2. Accounts Page

Purpose: manage multi-account settings and mode.

Table columns:

- Handle
- Platform
- Publishing mode (`manual_approval|full_autonomous`)
- Credential health
- Daily cadence target
- Status

Drawer details:

- Brand profile editor
- Banned terms/topics
- Posting windows
- Account safety strictness

Primary actions:

- `Add account`
- `Edit profile`
- `Pause account`

## 3. Niche Planner Page

Purpose: approve top 10 niches per account per cycle.

Main components:

- Account selector
- Planning date selector
- Recommended niche list (ranked 1..10)
- Score breakdown chips:
  - trend velocity
  - historical fit
  - safety score

Actions:

- `Approve selected niches`
- `Reject plan`
- `Regenerate recommendations`

## 4. Draft Queue Page

Purpose: approve/edit/reject generated drafts.

Layout:

- Left: filter rail
  - account
  - niche
  - format
  - compliance status
- Center: draft list cards
  - hook
  - thumbnail
  - compliance badge
  - suggested schedule
- Right: draft detail panel
  - media variant carousel
  - caption variants
  - hashtag set
  - policy notes

Actions per draft:

- `Approve`
- `Edit`
- `Reject`
- `Regenerate`

Bulk actions:

- `Approve all low-risk`
- `Export selected`

## 5. Calendar Page

Purpose: visualize and control upcoming posts.

Views:

- Day / Week / Month
- Account overlay toggle

Cards:

- status badge
- format icon
- niche label
- scheduled time

Actions:

- Drag to reschedule
- `Publish now`
- `Unschedule`

## 6. Validation Page

Purpose: evaluate post outcomes at 6h and 24h checkpoints.

Sections:

- Validation filters:
  - account
  - window (6h, 24h)
  - label (winner, neutral, underperformer)
- Post validation table:
  - post id
  - niche
  - score
  - label
  - top metric drivers
- Score distribution chart
- Failure reasons panel

Actions:

- `Create experiment from underperformers`
- `Promote winner template`

## 7. Experiments Page

Purpose: run and analyze A/B tests.

Widgets:

- Active experiments list
- Variant performance chart
- Confidence and sample size tracker
- Recommendation card

Actions:

- `Create experiment`
- `Pause`
- `Complete and apply`

## 8. Insights Page

Purpose: strategy-level trends by account and niche.

Charts:

- Engagement trend (7d/30d/90d)
- Niche leaderboard
- Template win rate heatmap
- Posting time performance map

Actions:

- `Apply optimizer recommendations`
- `Export report`

## 9. Settings Page

Tabs:

- Workspace roles and permissions
- Safety rules and banned terms
- Integrations (media providers, platform credentials)
- Job settings and retry policies

## UX Rules

- Every critical action should show optimistic state and server confirmation.
- Approval actions require explicit confirmation.
- All failures should provide actionable reason and retry option.
- Keep read/edit audit trail visible on draft and post detail views.

## MVP Screen Priority

1. Accounts
2. Niche Planner
3. Draft Queue
4. Calendar
5. Validation

The first release can defer advanced Insights and Settings sub-features.
