# Architecture

## Layers

```
presentation  →  HTTP adapters (FastAPI routers, Pydantic schemas, DI)
application   →  use cases + ports (interfaces)
domain        →  entities, period math, app errors
infrastructure→  SQLAlchemy, JWT, bcrypt, settings
```

Dependencies point inward. Use cases do not import FastAPI or `Session`.

## Persistence

Repositories implement application ports. ORM models live under `infrastructure/persistence`. Schema evolves with Alembic.

## Catalogs

Sellers and channels are rows in `catalog_items`, not application constants. Creating a sale with a new name ensures the catalog entry exists.

## Frontend

Vue 3 SPA. Session in `localStorage`. Period filter is persisted. Catalog options come from the API. Optional `VITE_API_URL` for deployed frontends; empty value uses same-origin / Vite proxy.
