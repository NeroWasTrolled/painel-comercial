from datetime import date
from decimal import Decimal

from app.domain.periods import (
    average_ticket,
    month_bounds,
    normalize_range,
    progress_pct,
    share_pct,
    week_bounds,
)


def test_week_bounds_monday_start():
    start, end = week_bounds(date(2026, 7, 14))  # Tuesday
    assert start == date(2026, 7, 13)
    assert end == date(2026, 7, 19)


def test_month_bounds():
    start, end = month_bounds(date(2026, 7, 14))
    assert start == date(2026, 7, 1)
    assert end == date(2026, 7, 31)


def test_normalize_range_swaps():
    assert normalize_range(date(2026, 7, 10), date(2026, 7, 1)) == (
        date(2026, 7, 1),
        date(2026, 7, 10),
    )


def test_progress_and_share():
    assert progress_pct(Decimal("50"), Decimal("100")) == 50.0
    assert progress_pct(Decimal("10"), Decimal("0")) == 0.0
    assert share_pct(Decimal("25"), Decimal("100")) == 25.0
    assert average_ticket(Decimal("100"), 4) == Decimal("25.00")
    assert average_ticket(Decimal("100"), 0) == Decimal("0")
