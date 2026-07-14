# Deploy

Target stack: API on Render, frontend on Vercel.

## API (Render)

Use [`render.yaml`](../render.yaml) or create a Python web service with root `backend`.

| Variable | Notes |
|----------|--------|
| `SECRET_KEY` | Strong random value |
| `DATABASE_URL` | Prefer Postgres in production; SQLite under `/tmp` is ephemeral |
| `CORS_ORIGINS` | Exact frontend origin(s), comma-separated |
| `AUTO_MIGRATE` | `false` when entrypoint already runs Alembic |
| `RUN_SEED_ON_STARTUP` | `true` only for disposable demos |

Health check: `GET /api/health`.

## Frontend (Vercel)

Root directory: `frontend`. Build: `npm run build`. Output: `dist`.

| Variable | Notes |
|----------|--------|
| `VITE_API_URL` | Public API URL without trailing slash |

## After deploy

Update the live demo link in the root README. Demo credentials come from [`backend/fixtures/demo.json`](../backend/fixtures/demo.json).
