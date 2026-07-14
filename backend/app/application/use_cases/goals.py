from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from app.application.dto import GoalUpdateInput
from app.application.ports.repositories import GoalRepository
from app.domain.entities import Goal
from app.domain.exceptions import ValidationError


class GetGoal:
    def __init__(
        self,
        goals: GoalRepository,
        *,
        default_weekly: Decimal,
        default_monthly: Decimal,
    ):
        self._goals = goals
        self._default_weekly = default_weekly
        self._default_monthly = default_monthly

    def execute(self) -> Goal:
        return self._goals.get_or_create(self._default_weekly, self._default_monthly)


class UpdateGoal:
    def __init__(
        self,
        goals: GoalRepository,
        *,
        default_weekly: Decimal,
        default_monthly: Decimal,
    ):
        self._goals = goals
        self._default_weekly = default_weekly
        self._default_monthly = default_monthly

    def execute(self, payload: GoalUpdateInput) -> Goal:
        if payload.weekly_amount is None and payload.monthly_amount is None:
            raise ValidationError("Informe weekly_amount e/ou monthly_amount")
        goal = self._goals.get_or_create(self._default_weekly, self._default_monthly)
        if payload.weekly_amount is not None:
            if payload.weekly_amount <= 0:
                raise ValidationError("Meta semanal deve ser maior que zero")
            goal.weekly_amount = payload.weekly_amount
        if payload.monthly_amount is not None:
            if payload.monthly_amount <= 0:
                raise ValidationError("Meta mensal deve ser maior que zero")
            goal.monthly_amount = payload.monthly_amount
        goal.updated_at = datetime.utcnow()
        return self._goals.save(goal)
