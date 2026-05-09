# Eval Harness

This directory contains a first-pass AI harness scaffold for reproducible workflow evaluation.

## Layout

- `tasks/`: task specs
- `datasets/`: JSONL evaluation cases
- `scorers/`: deterministic score functions
- `configs/`: run configs
- `runs/`: generated run artifacts
- `registry/`: prompt/policy/model version metadata

## Usage

From repo root:

```bash
make harness-run
```

Compare two stored run artifacts:

```bash
make harness-compare
```

`make harness-compare` evaluates regression thresholds from `evals/configs/thresholds.json` and fails with a non-zero exit code when thresholds are breached.

For local delivery gating without a PR pipeline:

```bash
make ready-gate
```

Reports are written to `evals/runs/reports/latest/release-gate.json` and `evals/runs/reports/latest/release-gate.md`.

## Notes

- Keep datasets small and deterministic in early phases.
- Every case should have explicit expected outputs and constraints.
- Extend scorers per workflow as harness coverage grows.
