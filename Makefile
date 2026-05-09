test-backend:
	cd backend && ./.venv/bin/python -m pytest

test-frontend:
	cd frontend && npm test

test:
	$(MAKE) test-backend
	$(MAKE) test-frontend
