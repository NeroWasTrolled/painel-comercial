from __future__ import annotations

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["AUTO_MIGRATE"] = "false"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret"

from app.infrastructure.database import Base, get_db  # noqa: E402
from app.infrastructure.persistence import models as _models  # noqa: F401, E402
from app.infrastructure.security.password import BcryptPasswordHasher  # noqa: E402
from app.infrastructure.persistence.models import (  # noqa: E402
    CatalogItemModel,
    GoalModel,
    UserModel,
)
from app.main import app  # noqa: E402
from decimal import Decimal
from datetime import datetime


@pytest.fixture()
def db_session() -> Generator:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        hasher = BcryptPasswordHasher()
        user = UserModel(
            username="admin",
            hashed_password=hasher.hash("demo1234"),
            full_name="Tester",
        )
        session.add(user)
        session.add(GoalModel(weekly_amount=Decimal("1000"), monthly_amount=Decimal("4000")))
        session.add(CatalogItemModel(kind="seller", name="Ana", active=True, created_at=datetime.utcnow()))
        session.add(
            CatalogItemModel(kind="channel", name="WhatsApp", active=True, created_at=datetime.utcnow())
        )
        session.commit()
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session) -> Generator[TestClient, None, None]:
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers(client: TestClient) -> dict[str, str]:
    res = client.post("/api/auth/login", json={"username": "admin", "password": "demo1234"})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
