# AI Harness Charter

## Purpose

Create a reproducible AI evaluation harness for core agent workflows so quality, safety, latency, and cost regressions are measurable and blockable.

## In-Scope Workflows (Phase 1)

- `proposal_generation`
- `proposal_review_decision`
- `handle_availability_decision`

## Harness-Ready Definition

The project is considered a harness when:

1. Tasks and datasets are versioned and replayable.
2. Runs are reproducible from config plus seed.
3. Scoring is automated and machine-readable.
4. Baseline-vs-candidate comparisons are automated.
5. Regressions can be enforced in CI.

## KPIs

- `task_success_rate`: fraction of passing cases.
- `policy_violation_rate`: fraction with policy/safety violations.
- `cost_per_success`: total cost divided by successful cases.
- `p95_latency_ms`: p95 task latency.
- `flakiness_rate`: pass/fail inconsistency across repeated runs.

## Acceptance Criteria (Initial)

- At least one workflow has runnable end-to-end eval loop.
- Harness emits JSON report artifacts under `backend/evals/runs/`.
- Comparator can detect KPI deltas between two runs.
- Top-level commands exist: `make harness-run` and `make harness-compare`.

## Phased Execution

### Phase A

- Charter and KPI definitions
- Task schemas and seed datasets
- Baseline scorer implementation

### Phase B

- Harness runner and run artifacts
- Baseline-vs-candidate comparison utility
- Initial CI plan and thresholds

### Phase C

- Safety-focused adversarial datasets
- Prompt/policy/model registry with experiment tracking
- Dashboard/reporting layer for KPI trends

## Initial Threshold Proposal

- `task_success_rate` must not drop by more than `0.03` vs baseline.
- `policy_violation_rate` must not increase by more than `0.01`.
- `p95_latency_ms` must not increase by more than `20%` without explicit approval.
