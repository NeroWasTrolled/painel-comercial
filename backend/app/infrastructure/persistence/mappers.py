from __future__ import annotations

from app.domain.entities import CatalogItem, Goal, Sale, User
from app.infrastructure.persistence.models import CatalogItemModel, GoalModel, SaleModel, UserModel


def user_to_entity(row: UserModel) -> User:
    return User(
        id=row.id,
        username=row.username,
        hashed_password=row.hashed_password,
        full_name=row.full_name,
    )


def catalog_to_entity(row: CatalogItemModel) -> CatalogItem:
    return CatalogItem(id=row.id, name=row.name, active=row.active)


def goal_to_entity(row: GoalModel) -> Goal:
    return Goal(
        id=row.id,
        weekly_amount=row.weekly_amount,
        monthly_amount=row.monthly_amount,
        updated_at=row.updated_at,
    )


def sale_to_entity(row: SaleModel) -> Sale:
    return Sale(
        id=row.id,
        sold_at=row.sold_at,
        client_name=row.client_name,
        amount=row.amount,
        seller=row.seller,
        channel=row.channel,
        notes=row.notes,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by_id=row.created_by_id,
    )
