from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


@dataclass(slots=True)
class User:
    id: int
    username: str
    hashed_password: str
    full_name: str


@dataclass(slots=True)
class CatalogItem:
    id: int
    name: str
    active: bool = True


@dataclass(slots=True)
class Goal:
    id: int
    weekly_amount: Decimal
    monthly_amount: Decimal
    updated_at: datetime


@dataclass(slots=True)
class Sale:
    id: int
    sold_at: date
    client_name: str
    amount: Decimal
    seller: str
    channel: str
    notes: str | None
    created_at: datetime
    updated_at: datetime | None
    created_by_id: int | None = None
