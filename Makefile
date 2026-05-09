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
