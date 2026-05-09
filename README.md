# Social Multi-Account Agent Platform

Monorepo for an Instagram-first multi-account content operations platform with:

- FastAPI backend for orchestration and validation APIs
- Next.js dashboard for approvals and monitoring
- TDD-first baseline tests for engagement validation, optimizer logic, and API flows

## Structure

- `backend/` FastAPI service and unit/API tests
- `frontend/` Next.js web dashboard shell and component/unit tests
- `docs/` architecture and implementation specs

## Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pytest
```

Run API:

```bash
uvicorn app.main:app --reload
```

Runs on `http://127.0.0.1:8000` by default with CORS enabled for local Next.js origins.

### Instagram Handle Availability (Best-Effort)

Endpoint:

```bash
GET /api/v1/integrations/instagram/handle-availability?handle=@aiprod.playbook
```

Response status values:

- `taken`: profile currently exists
- `likely_available`: profile not found by lookup
- `unknown`: request could not determine availability
- `invalid`: handle format invalid

Optional env vars:

```bash
INSTAGRAM_HANDLE_CHECK_TIMEOUT_SECONDS=8.0
INSTAGRAM_WEB_APP_ID=936619743392459
```

Note:

- This endpoint is a best-effort lookup and is not an official reservation API.
- Primary signal uses Instagram `web_profile_info`; when unauthorized (for example, `401/403`), the service falls back to profile-page title heuristics.
- For higher-confidence checks in production, plan on a credentialed/official integration path rather than relying only on public-page behavior.

### AI Media Generation (Proposal Samples)

Proposal samples can use real AI media providers (image/video) via the backend adapter.

Environment variables:

```bash
MEDIA_GENERATION_MODE=auto
REPLICATE_API_TOKEN=your_token_here
REPLICATE_IMAGE_MODEL_VERSION=your_image_model_version_id
REPLICATE_VIDEO_MODEL_VERSION=your_video_model_version_id
REPLICATE_RATE_LIMIT_MAX_RETRIES=2
REPLICATE_RATE_LIMIT_BASE_DELAY_SECONDS=2.0
REPLICATE_RATE_LIMIT_MAX_DELAY_SECONDS=12.0
ALLOW_MEDIA_PREDICTION_POLLING=false
```

You can set these in a `.env` file instead of exporting in shell.

Quick start:

```bash
cp .env.example .env
# edit .env with your values
```

The backend auto-loads env vars from:

- `backend/.env`
- `.env` at repo root

with shell-exported vars still taking precedence.

Modes:

- `auto` (default): use Replicate when configured, otherwise simulated preview assets.
- `replicate`: force Replicate (requires token + model version IDs).
- `simulate`: always use deterministic preview assets (no external calls).

Notes:

- Replicate may return async statuses for some video models; the UI will show provider/status and either an asset URL or a pending message.
- Proposal sample payloads include `asset_type`, `provider`, `generation_status`, and `asset_url`.
- Proposal sample payloads also include throttling metadata: `rate_limited` and `retry_count`.
- By default, prediction polling is disabled (`ALLOW_MEDIA_PREDICTION_POLLING=false`) so Replicate usage stays limited to the generate flow.
- On Replicate `HTTP 429`, the backend now retries with bounded backoff before falling back (in `auto` mode), so generation slows down rather than exiting early.

## Frontend

```bash
cd frontend
npm install
npm test
npm run dev
```

For faster cold starts in local development, prefer:

```bash
cd frontend
npm run dev:turbo
```

Optional env var:

```bash
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

If omitted, the frontend defaults to `http://127.0.0.1:8000/api/v1`.

## Run Both

Open two terminals:

```bash
cd backend && source .venv/bin/activate && uvicorn app.main:app --reload
```

```bash
cd frontend && npm run dev
```

If you want the faster local compiler instead:

```bash
cd frontend && npm run dev:turbo
```

## Frontend Recovery Notes

If the proposals pages start returning 500s with missing `.next/server/app/...` files, or the browser shows stale chunk 404s after a restart, the frontend dev cache is stale rather than blocked by firewall.

Use this recovery sequence:

```bash
cd frontend
lsof -ti tcp:3000 | xargs -r kill
rm -rf .next
npm run dev:turbo
```

Notes:

- The first request after deleting `.next` can be slow because Next.js must cold-compile the route graph again.
- The backend already allows `http://localhost:3000` and `http://127.0.0.1:3000`, so local CORS is not the usual cause here.
- On this machine, the macOS application firewall was disabled during verification, so firewall was not part of the failure chain.

## TDD Flow Used

1. Added failing tests in `backend/tests` and `frontend/tests`.
2. Implemented minimal code to satisfy behavior.
3. Kept interfaces aligned with planning docs in `docs/`.

## AI Harness (In Progress)

The repository now includes a first-pass AI harness scaffold under `backend/evals/`.

Current capabilities:

- Versioned task and dataset files for agent workflows
- Deterministic scorer interface and baseline proposal-generation scorer
- Reproducible harness runner that writes JSON artifacts under `backend/evals/runs/`
- Run-to-run comparator for regression checks

Run harness:

```bash
make harness-run
```

Compare runs (example defaults):

```bash
make harness-compare
```

The compare command applies threshold gates from `backend/evals/configs/thresholds.json` and exits non-zero on regression.

Run local delivery gate (for non-PR personal workflow):

```bash
make ready-gate
```

This command executes harness tests, baseline and candidate runs, and threshold-gated comparison. It writes delivery reports to `backend/evals/runs/reports/latest/`.

Planning and acceptance criteria are documented in `docs/harness/charter.md`.
