from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal


@dataclass(slots=True)
class SaleCreateInput:
    sold_at: date
    client_name: str
    amount: Decimal
    seller: str
    channel: str
    notes: str | None = None


@dataclass(slots=True)
class SaleUpdateInput:
    sold_at: date | None = None
    client_name: str | None = None
    amount: Decimal | None = None
    seller: str | None = None
    channel: str | None = None
    notes: str | None = None
    fields_set: frozenset[str] = field(default_factory=frozenset)


@dataclass(slots=True)
class SaleFilter:
    from_date: date
    to_date: date
    seller: str | None = None
    channel: str | None = None
    q: str | None = None
    page: int = 1
    page_size: int = 20


@dataclass(slots=True)
class SaleListResult:
    items: list
    total: int
    page: int
    page_size: int
    pages: int


@dataclass(slots=True)
class DailyPoint:
    day: date
    revenue: Decimal
    sales_count: int


@dataclass(slots=True)
class BreakdownItem:
    name: str
    revenue: Decimal
    sales_count: int
    share_pct: float


@dataclass(slots=True)
class MetricsResult:
    period_from: date
    period_to: date
    revenue: Decimal
    sales_count: int
    average_ticket: Decimal
    weekly_goal: Decimal
    monthly_goal: Decimal
    week_revenue: Decimal
    month_revenue: Decimal
    goal_progress_pct: float
    month_goal_progress_pct: float
    series: list[DailyPoint]
    by_seller: list[BreakdownItem]
    by_channel: list[BreakdownItem]


@dataclass(slots=True)
class GoalUpdateInput:
    weekly_amount: Decimal | None = None
    monthly_amount: Decimal | None = None


@dataclass(slots=True)
class AuthResult:
    access_token: str
    token_type: str
    full_name: str


@dataclass(slots=True)
class MetaOptionsResult:
    sellers: list[str]
    channels: list[str]
