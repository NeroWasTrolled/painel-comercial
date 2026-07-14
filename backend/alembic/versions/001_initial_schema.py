"""initial schema"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _has_table(name: str) -> bool:
    bind = op.get_bind()
    return sa.inspect(bind).has_table(name)


def upgrade() -> None:
    if not _has_table("users"):
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("username", sa.String(length=64), nullable=False),
            sa.Column("hashed_password", sa.String(length=255), nullable=False),
            sa.Column("full_name", sa.String(length=120), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_users_id", "users", ["id"])
        op.create_index("ix_users_username", "users", ["username"], unique=True)

    if not _has_table("catalog_items"):
        op.create_table(
            "catalog_items",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("kind", sa.String(length=32), nullable=False),
            sa.Column("name", sa.String(length=80), nullable=False),
            sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("kind", "name", name="uq_catalog_kind_name"),
        )
        op.create_index("ix_catalog_items_kind", "catalog_items", ["kind"])
        op.create_index("ix_catalog_items_name", "catalog_items", ["name"])

    if not _has_table("goals"):
        op.create_table(
            "goals",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("weekly_amount", sa.Numeric(12, 2), nullable=False),
            sa.Column("monthly_amount", sa.Numeric(12, 2), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )

    if not _has_table("sales"):
        op.create_table(
            "sales",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("sold_at", sa.Date(), nullable=False),
            sa.Column("client_name", sa.String(length=160), nullable=False),
            sa.Column("amount", sa.Numeric(12, 2), nullable=False),
            sa.Column("seller", sa.String(length=80), nullable=False),
            sa.Column("channel", sa.String(length=40), nullable=False),
            sa.Column("notes", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.Column("created_by_id", sa.Integer(), nullable=True),
            sa.ForeignKeyConstraint(["created_by_id"], ["users.id"]),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_sales_id", "sales", ["id"])
        op.create_index("ix_sales_sold_at", "sales", ["sold_at"])
        op.create_index("ix_sales_client_name", "sales", ["client_name"])
        op.create_index("ix_sales_seller", "sales", ["seller"])
        op.create_index("ix_sales_channel", "sales", ["channel"])


def downgrade() -> None:
    if _has_table("sales"):
        op.drop_table("sales")
    if _has_table("goals"):
        op.drop_table("goals")
    if _has_table("catalog_items"):
        op.drop_table("catalog_items")
    if _has_table("users"):
        op.drop_table("users")
