from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.infrastructure.config import settings
from app.infrastructure.database import engine
from app.infrastructure.persistence import models as _models  # noqa: F401
from app.presentation.error_handlers import register_error_handlers
from app.presentation.routers import auth, catalogs, goals, meta, metrics, sales


def run_migrations() -> None:
    from pathlib import Path

    from alembic import command
    from alembic.config import Config

    root = Path(__file__).resolve().parent.parent
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "alembic"))
    cfg.set_main_option("sqlalchemy.url", settings.database_url)
    command.upgrade(cfg, "head")


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.auto_migrate:
        run_migrations()
    yield
    engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)

app.include_router(auth.router)
app.include_router(meta.router)
app.include_router(catalogs.router)
app.include_router(sales.router)
app.include_router(metrics.router)
app.include_router(goals.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "version": settings.app_version}
