from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.application.dto import BreakdownItem, DailyPoint, SaleFilter
from app.domain.entities import CatalogItem, Goal, Sale, User
from app.domain.periods import share_pct
from app.infrastructure.persistence.mappers import (
    catalog_to_entity,
    goal_to_entity,
    sale_to_entity,
    user_to_entity,
)
from app.infrastructure.persistence.models import CatalogItemModel, GoalModel, SaleModel, UserModel


class SqlAlchemyUserRepository:
    def __init__(self, db: Session):
        self._db = db

    def get_by_username(self, username: str) -> User | None:
        row = self._db.query(UserModel).filter(UserModel.username == username).first()
        return user_to_entity(row) if row else None

    def get_by_id(self, user_id: int) -> User | None:
        row = self._db.query(UserModel).filter(UserModel.id == user_id).first()
        return user_to_entity(row) if row else None


class SqlAlchemyCatalogRepository:
    def __init__(self, db: Session):
        self._db = db

    def list_names(self, kind: str, *, active_only: bool = True) -> list[str]:
        q = self._db.query(CatalogItemModel.name).filter(CatalogItemModel.kind == kind)
        if active_only:
            q = q.filter(CatalogItemModel.active.is_(True))
        rows = q.order_by(CatalogItemModel.name).all()
        return [r[0] for r in rows]

    def list_items(self, kind: str, *, active_only: bool = True) -> list[CatalogItem]:
        q = self._db.query(CatalogItemModel).filter(CatalogItemModel.kind == kind)
        if active_only:
            q = q.filter(CatalogItemModel.active.is_(True))
        return [catalog_to_entity(r) for r in q.order_by(CatalogItemModel.name).all()]

    def ensure(self, kind: str, name: str) -> CatalogItem:
        row = (
            self._db.query(CatalogItemModel)
            .filter(CatalogItemModel.kind == kind, CatalogItemModel.name == name)
            .first()
        )
        if row:
            if not row.active:
                row.active = True
                self._db.commit()
                self._db.refresh(row)
            return catalog_to_entity(row)
        return self.create(kind, name)

    def create(self, kind: str, name: str) -> CatalogItem:
        row = CatalogItemModel(kind=kind, name=name, active=True)
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return catalog_to_entity(row)

    def deactivate(self, kind: str, item_id: int) -> CatalogItem:
        row = (
            self._db.query(CatalogItemModel)
            .filter(CatalogItemModel.kind == kind, CatalogItemModel.id == item_id)
            .first()
        )
        if not row:
            raise LookupError(item_id)
        row.active = False
        self._db.commit()
        self._db.refresh(row)
        return catalog_to_entity(row)


class SqlAlchemyGoalRepository:
    def __init__(self, db: Session):
        self._db = db

    def get(self) -> Goal | None:
        row = self._db.query(GoalModel).first()
        return goal_to_entity(row) if row else None

    def get_or_create(self, weekly: Decimal, monthly: Decimal) -> Goal:
        row = self._db.query(GoalModel).first()
        if row:
            return goal_to_entity(row)
        row = GoalModel(weekly_amount=weekly, monthly_amount=monthly)
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return goal_to_entity(row)

    def save(self, goal: Goal) -> Goal:
        row = self._db.query(GoalModel).filter(GoalModel.id == goal.id).first()
        if not row:
            row = GoalModel(
                weekly_amount=goal.weekly_amount,
                monthly_amount=goal.monthly_amount,
                updated_at=goal.updated_at,
            )
            self._db.add(row)
        else:
            row.weekly_amount = goal.weekly_amount
            row.monthly_amount = goal.monthly_amount
            row.updated_at = goal.updated_at
        self._db.commit()
        self._db.refresh(row)
        return goal_to_entity(row)


class SqlAlchemySaleRepository:
    def __init__(self, db: Session):
        self._db = db

    def _filtered_query(self, filters: SaleFilter):
        q = self._db.query(SaleModel).filter(
            SaleModel.sold_at >= filters.from_date,
            SaleModel.sold_at <= filters.to_date,
        )
        if filters.seller:
            q = q.filter(SaleModel.seller == filters.seller)
        if filters.channel:
            q = q.filter(SaleModel.channel == filters.channel)
        if filters.q:
            like = f"%{filters.q.strip()}%"
            q = q.filter(
                or_(
                    SaleModel.client_name.ilike(like),
                    SaleModel.notes.ilike(like),
                    SaleModel.seller.ilike(like),
                )
            )
        return q

    def list(self, filters: SaleFilter) -> tuple[list[Sale], int]:
        q = self._filtered_query(filters)
        total = q.count()
        rows = (
            q.order_by(SaleModel.sold_at.desc(), SaleModel.id.desc())
            .offset((filters.page - 1) * filters.page_size)
            .limit(filters.page_size)
            .all()
        )
        return [sale_to_entity(r) for r in rows], total

    def get(self, sale_id: int) -> Sale | None:
        row = self._db.query(SaleModel).filter(SaleModel.id == sale_id).first()
        return sale_to_entity(row) if row else None

    def create(self, sale: Sale) -> Sale:
        row = SaleModel(
            sold_at=sale.sold_at,
            client_name=sale.client_name,
            amount=sale.amount,
            seller=sale.seller,
            channel=sale.channel,
            notes=sale.notes,
            created_by_id=sale.created_by_id,
        )
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return sale_to_entity(row)

    def update(self, sale: Sale) -> Sale:
        row = self._db.query(SaleModel).filter(SaleModel.id == sale.id).first()
        if not row:
            raise LookupError(sale.id)
        row.sold_at = sale.sold_at
        row.client_name = sale.client_name
        row.amount = sale.amount
        row.seller = sale.seller
        row.channel = sale.channel
        row.notes = sale.notes
        row.updated_at = sale.updated_at
        self._db.commit()
        self._db.refresh(row)
        return sale_to_entity(row)

    def delete(self, sale_id: int) -> bool:
        row = self._db.query(SaleModel).filter(SaleModel.id == sale_id).first()
        if not row:
            return False
        self._db.delete(row)
        self._db.commit()
        return True

    def list_for_export(self, filters: SaleFilter) -> list[Sale]:
        rows = (
            self._filtered_query(filters)
            .order_by(SaleModel.sold_at.desc(), SaleModel.id.desc())
            .all()
        )
        return [sale_to_entity(r) for r in rows]

    def sum_range(self, start: date, end: date) -> tuple[Decimal, int]:
        row = (
            self._db.query(
                func.coalesce(func.sum(SaleModel.amount), 0),
                func.count(SaleModel.id),
            )
            .filter(SaleModel.sold_at >= start, SaleModel.sold_at <= end)
            .one()
        )
        return Decimal(row[0]), int(row[1])

    def daily_series(self, start: date, end: date) -> list[DailyPoint]:
        rows = (
            self._db.query(
                SaleModel.sold_at.label("day"),
                func.sum(SaleModel.amount).label("revenue"),
                func.count(SaleModel.id).label("sales_count"),
            )
            .filter(SaleModel.sold_at >= start, SaleModel.sold_at <= end)
            .group_by(SaleModel.sold_at)
            .order_by(SaleModel.sold_at)
            .all()
        )
        return [
            DailyPoint(
                day=r.day,
                revenue=Decimal(r.revenue),
                sales_count=int(r.sales_count),
            )
            for r in rows
        ]

    def breakdown_by(self, field: str, start: date, end: date) -> list[BreakdownItem]:
        column = SaleModel.seller if field == "seller" else SaleModel.channel
        rows = (
            self._db.query(
                column.label("name"),
                func.sum(SaleModel.amount).label("revenue"),
                func.count(SaleModel.id).label("sales_count"),
            )
            .filter(SaleModel.sold_at >= start, SaleModel.sold_at <= end)
            .group_by(column)
            .order_by(func.sum(SaleModel.amount).desc())
            .all()
        )
        total = sum((Decimal(r.revenue) for r in rows), Decimal("0"))
        return [
            BreakdownItem(
                name=r.name,
                revenue=Decimal(r.revenue),
                sales_count=int(r.sales_count),
                share_pct=share_pct(Decimal(r.revenue), total),
            )
            for r in rows
        ]
