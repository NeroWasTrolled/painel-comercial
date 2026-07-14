from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from app.application.dto import DailyPoint, MetricsResult
from app.application.ports.repositories import GoalRepository, SaleRepository
from app.application.use_cases.goals import GetGoal
from app.domain.periods import (
    average_ticket,
    month_bounds,
    normalize_range,
    progress_pct,
    week_bounds,
)


class ComputeMetrics:
    def __init__(
        self,
        sales: SaleRepository,
        goals: GoalRepository,
        *,
        default_weekly: Decimal,
        default_monthly: Decimal,
    ):
        self._sales = sales
        self._get_goal = GetGoal(
            goals,
            default_weekly=default_weekly,
            default_monthly=default_monthly,
        )

    def execute(self, from_date: date, to_date: date) -> MetricsResult:
        from_date, to_date = normalize_range(from_date, to_date)
        revenue, count = self._sales.sum_range(from_date, to_date)
        goal = self._get_goal.execute()

        week_start, week_end = week_bounds()
        month_start, month_end = month_bounds()
        week_revenue, _ = self._sales.sum_range(week_start, week_end)
        month_revenue, _ = self._sales.sum_range(month_start, month_end)

        daily = {p.day: p for p in self._sales.daily_series(from_date, to_date)}
        series: list[DailyPoint] = []
        cursor = from_date
        while cursor <= to_date:
            point = daily.get(cursor)
            series.append(
                point
                or DailyPoint(day=cursor, revenue=Decimal("0"), sales_count=0)
            )
            cursor += timedelta(days=1)

        return MetricsResult(
            period_from=from_date,
            period_to=to_date,
            revenue=revenue,
            sales_count=count,
            average_ticket=average_ticket(revenue, count),
            weekly_goal=goal.weekly_amount,
            monthly_goal=goal.monthly_amount,
            week_revenue=week_revenue,
            month_revenue=month_revenue,
            goal_progress_pct=progress_pct(week_revenue, goal.weekly_amount),
            month_goal_progress_pct=progress_pct(month_revenue, goal.monthly_amount),
            series=series,
            by_seller=self._sales.breakdown_by("seller", from_date, to_date),
            by_channel=self._sales.breakdown_by("channel", from_date, to_date),
        )
