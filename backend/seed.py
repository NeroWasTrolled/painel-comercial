from __future__ import annotations

import json
import random
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from alembic import command
from alembic.config import Config

from app.infrastructure.config import settings
from app.infrastructure.database import SessionLocal
from app.infrastructure.persistence.models import CatalogItemModel, GoalModel, SaleModel, UserModel
from app.infrastructure.security.password import BcryptPasswordHasher

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "demo.json"
ROOT = Path(__file__).resolve().parent


def _load_fixture() -> dict:
    with FIXTURES.open(encoding="utf-8") as fh:
        return json.load(fh)


def _migrate() -> None:
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "alembic"))
    cfg.set_main_option("sqlalchemy.url", settings.database_url)
    command.upgrade(cfg, "head")



def seed(force: bool = False) -> None:
    _migrate()
    data = _load_fixture()
    hasher = BcryptPasswordHasher()
    db = SessionLocal()
    try:
        username = data["user"]["username"]
        existing = db.query(UserModel).filter(UserModel.username == username).first()
        if existing and not force:
            print("Banco já possui dados. Use --force para recriar o seed demo.")
            return

        if force:
            db.query(SaleModel).delete()
            db.query(CatalogItemModel).delete()
            db.query(GoalModel).delete()
            db.query(UserModel).delete()
            db.commit()

        user = db.query(UserModel).filter(UserModel.username == username).first()
        if not user:
            user = UserModel(
                username=username,
                hashed_password=hasher.hash(data["user"]["password"]),
                full_name=data["user"]["full_name"],
            )
            db.add(user)
            db.flush()

        if not db.query(GoalModel).first():
            goals = data["goals"]
            db.add(
                GoalModel(
                    weekly_amount=Decimal(str(goals["weekly_amount"])),
                    monthly_amount=Decimal(str(goals["monthly_amount"])),
                )
            )

        for name in data.get("sellers", []):
            if not db.query(CatalogItemModel).filter_by(kind="seller", name=name).first():
                db.add(CatalogItemModel(kind="seller", name=name, active=True))
        for name in data.get("channels", []):
            if not db.query(CatalogItemModel).filter_by(kind="channel", name=name).first():
                db.add(CatalogItemModel(kind="channel", name=name, active=True))
        db.flush()

        sample = data["sample_sales"]
        sellers = data["sellers"]
        channels = data["channels"]
        clients = sample["clients"]
        amounts = sample["amounts"]
        notes = sample["notes"]
        today = date.today()
        start = today - timedelta(days=int(sample.get("days_back", 28)))
        rng = random.Random(42)
        sales: list[SaleModel] = []
        cursor = start
        while cursor <= today:
            n = rng.randint(0, 2) if cursor.weekday() >= 5 else rng.randint(1, 4)
            for _ in range(n):
                sales.append(
                    SaleModel(
                        sold_at=cursor,
                        client_name=rng.choice(clients),
                        amount=Decimal(str(rng.choice(amounts))),
                        seller=rng.choice(sellers),
                        channel=rng.choice(channels),
                        notes=rng.choice(notes),
                        created_by_id=user.id,
                    )
                )
            cursor += timedelta(days=1)

        db.add_all(sales)
        db.commit()
        print(
            f"Seed ok: {username} / {data['user']['password']} · {len(sales)} vendas · "
            f"catálogos: {len(sellers)} vendedores, {len(channels)} canais"
        )
    finally:
        db.close()


if __name__ == "__main__":
    import sys

    seed(force="--force" in sys.argv)
