test-backend:
	cd backend && ./.venv/bin/python -m pytest

test-frontend:
	cd frontend && npm test

test:
	$(MAKE) test-backend
	$(MAKE) test-frontend

harness-run:
	cd backend && PYTHONPATH=. ./.venv/bin/python evals/run_harness.py --config evals/configs/baseline.json

harness-compare:
	cd backend && PYTHONPATH=. ./.venv/bin/python evals/compare_runs.py --baseline evals/runs/baseline.json --candidate evals/runs/candidate.json --thresholds evals/configs/thresholds.json

ready-gate:
	cd backend && PYTHONPATH=. ./.venv/bin/python evals/release_gate.py --config evals/configs/release_gate.json --output-dir evals/runs/reports/latest

shadow-eval:
	cd backend && PYTHONPATH=. ./.venv/bin/python evals/run_shadow_eval.py --limit 200 --output evals/runs/reports/latest/shadow-eval.json

shadow-export:
	cd backend && PYTHONPATH=. ./.venv/bin/python evals/export_shadow_dataset.py --limit 200 --output evals/datasets/shadow_proposal_generation.sample.jsonl

failure-promote:
	cd backend && PYTHONPATH=. ./.venv/bin/python evals/promote_failure_cases.py --limit 100 --output evals/datasets/curation_queue.jsonl

agent-ops-report:
	cd backend && PYTHONPATH=. ./.venv/bin/python evals/build_agent_ops_report.py --release-gate evals/runs/reports/latest/release-gate.json --shadow-eval evals/runs/reports/latest/shadow-eval.json --output-dir evals/runs/reports/latest

agent-loop:
	$(MAKE) ready-gate
	$(MAKE) shadow-eval
	$(MAKE) agent-ops-report
