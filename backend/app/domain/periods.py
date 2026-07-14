from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal


def week_bounds(today: date | None = None) -> tuple[date, date]:
    today = today or date.today()
    start = today - timedelta(days=today.weekday())
    return start, start + timedelta(days=6)


def month_bounds(today: date | None = None) -> tuple[date, date]:
    today = today or date.today()
    start = today.replace(day=1)
    if today.month == 12:
        end = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
    else:
        end = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
    return start, end


def normalize_range(from_date: date, to_date: date) -> tuple[date, date]:
    if to_date < from_date:
        return to_date, from_date
    return from_date, to_date


def average_ticket(revenue: Decimal, count: int) -> Decimal:
    if not count:
        return Decimal("0")
    return (revenue / count).quantize(Decimal("0.01"))


def progress_pct(actual: Decimal, goal: Decimal) -> float:
    if not goal:
        return 0.0
    return round(float((actual / goal) * 100), 1)


def share_pct(part: Decimal, total: Decimal) -> float:
    base = total if total else Decimal("1")
    return round(float(part / base * 100), 1)
