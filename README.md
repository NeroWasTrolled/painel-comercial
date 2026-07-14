# Painel Comercial

[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2f6b54)](.github/workflows/ci.yml)

Operational sales dashboard built as a reusable base: **Vue 3**, **FastAPI**, **SQLite**, Clean Architecture.

Live demo: _configure after deploy_ — see [docs/deploy.md](docs/deploy.md).

![Overview](portfolio/assets/painel-comercial.jpg)

![Sales](portfolio/assets/painel-comercial-vendas.jpg)

## Highlights

- Clean Architecture on the API (domain → application → infrastructure → presentation)
- JWT auth, Alembic migrations, repository ports
- Dynamic seller/channel catalogs (no hardcoded business lists)
- Period metrics, goals, CSV export
- Vue UX: toasts, confirmations, mobile nav, debounced search, persisted period filter
- Docker Compose, GitHub Actions (unit + build + e2e smoke)

## Stack

| Layer | Tech |
|-------|------|
| API | FastAPI, SQLAlchemy, Alembic, Pydantic Settings |
| UI | Vue 3, Vue Router, Chart.js, Vite |
| Quality | pytest, Playwright, CI |

Architecture notes: [docs/architecture.md](docs/architecture.md) · ADRs: [docs/adr/](docs/adr/)

## Quick start

### API

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python seed.py --force
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8010
```

### UI

```powershell
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173

Demo user from [`backend/fixtures/demo.json`](backend/fixtures/demo.json) (default `admin` / `demo1234`).

### Docker

```powershell
docker compose up --build
```

- UI: http://localhost:8080  
- API: http://localhost:8010  

### Tests

```powershell
cd backend
python -m pytest -q

cd ..\frontend
npm run test:e2e
```

API must be reachable on `127.0.0.1:8010` for e2e (Vite proxies `/api`).

## Project layout

```
backend/app/
  domain/
  application/
  infrastructure/
  presentation/
backend/fixtures/demo.json
frontend/src/
docs/
```

## Extending

1. New use case → port → infrastructure adapter → thin router  
2. New sale field → entity + ORM + Alembic + schema + form  
3. Postgres → set `DATABASE_URL`  
4. Demo data → edit fixtures and re-run `seed.py --force`

## License

MIT — see [LICENSE](LICENSE).
