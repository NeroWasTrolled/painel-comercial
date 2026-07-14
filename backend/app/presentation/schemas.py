from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    full_name: str


class LoginRequest(BaseModel):
    username: str
    password: str


class UserMe(BaseModel):
    id: int
    username: str
    full_name: str


class SaleCreate(BaseModel):
    sold_at: date
    client_name: str = Field(min_length=1, max_length=160)
    amount: Decimal = Field(gt=0)
    seller: str = Field(min_length=1, max_length=80)
    channel: str = Field(min_length=1, max_length=40)
    notes: str | None = Field(default=None, max_length=500)


class SaleUpdate(BaseModel):
    sold_at: date | None = None
    client_name: str | None = Field(default=None, min_length=1, max_length=160)
    amount: Decimal | None = Field(default=None, gt=0)
    seller: str | None = Field(default=None, min_length=1, max_length=80)
    channel: str | None = Field(default=None, max_length=40)
    notes: str | None = Field(default=None, max_length=500)


class SaleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sold_at: date
    client_name: str
    amount: Decimal
    seller: str
    channel: str
    notes: str | None = None
    created_at: datetime
    updated_at: datetime | None = None


class SaleListOut(BaseModel):
    items: list[SaleOut]
    total: int
    page: int
    page_size: int
    pages: int


class GoalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    weekly_amount: Decimal
    monthly_amount: Decimal
    updated_at: datetime


class GoalUpdate(BaseModel):
    weekly_amount: Decimal | None = Field(default=None, gt=0)
    monthly_amount: Decimal | None = Field(default=None, gt=0)


class DailyPoint(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    day: date
    revenue: Decimal
    sales_count: int


class BreakdownItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    revenue: Decimal
    sales_count: int
    share_pct: float


class MetricsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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


class MetaOptions(BaseModel):
    sellers: list[str]
    channels: list[str]


class CatalogItemOut(BaseModel):
    id: int
    name: str
    active: bool = True


class CatalogCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
