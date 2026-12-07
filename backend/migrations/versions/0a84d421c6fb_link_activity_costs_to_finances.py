"""Link activity costs to financial transactions.

Revision ID: 0a84d421c6fb
Revises: 91f4bca7e620
Create Date: 2026-12-06
"""
from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal
from uuid import uuid4

import sqlalchemy as sa
from alembic import op

revision: str = "0a84d421c6fb"
down_revision: str | Sequence[str] | None = "91f4bca7e620"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


ACTIVITY_CATEGORIES = {
    "PLANTING": "seeds",
    "IRRIGATION": "irrigation",
    "FERTILIZATION": "fertilizer",
    "SPRAYING": "pesticides",
    "PEST_CONTROL": "pesticides",
    "WEEDING": "labour",
    "HARVESTING": "labour",
    "LAND_PREPARATION": "labour",
    "MAINTENANCE": "equipment",
    "OTHER": "other_expense",
}


def upgrade() -> None:
    """Create linked expense records for positive-cost activities."""
    with op.batch_alter_table("financial_transactions") as batch_op:
        batch_op.add_column(
            sa.Column("source_activity_id", sa.Uuid(), nullable=True),
        )
        batch_op.create_foreign_key(
            "fk_financial_transactions_source_activity_id_farm_activities",
            "farm_activities",
            ["source_activity_id"],
            ["id"],
            ondelete="CASCADE",
        )
        batch_op.create_unique_constraint(
            "uq_financial_transactions_source_activity_id",
            ["source_activity_id"],
        )

    connection = op.get_bind()
    activities = sa.table(
        "farm_activities",
        sa.column("id", sa.Uuid()),
        sa.column("farm_id", sa.Uuid()),
        sa.column("activity_type", sa.String()),
        sa.column("activity_date", sa.Date()),
        sa.column("title", sa.String()),
        sa.column("cost", sa.Float()),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )
    farms = sa.table(
        "farms",
        sa.column("id", sa.Uuid()),
        sa.column("owner_id", sa.Uuid()),
    )
    transactions = sa.table(
        "financial_transactions",
        sa.column("id", sa.Uuid()),
        sa.column("farm_id", sa.Uuid()),
        sa.column("created_by_id", sa.Uuid()),
        sa.column("transaction_type", sa.String()),
        sa.column("category", sa.String()),
        sa.column("amount", sa.Numeric(14, 2)),
        sa.column("currency_code", sa.String(3)),
        sa.column("transaction_date", sa.Date()),
        sa.column("description", sa.Text()),
        sa.column("source_activity_id", sa.Uuid()),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )
    query = (
        sa.select(
            activities.c.id,
            activities.c.farm_id,
            farms.c.owner_id,
            activities.c.activity_type,
            activities.c.activity_date,
            activities.c.title,
            activities.c.cost,
            activities.c.created_at,
            activities.c.updated_at,
        )
        .join(farms, farms.c.id == activities.c.farm_id)
        .where(activities.c.cost.is_not(None), activities.c.cost > 0)
        .order_by(activities.c.id)
        .limit(500)
    )
    last_activity_id = None

    while True:
        page_query = query
        if last_activity_id is not None:
            page_query = page_query.where(activities.c.id > last_activity_id)
        rows = connection.execute(page_query).mappings().all()
        if not rows:
            break

        transaction_batch = []
        activity_batch = []

        for row in rows:
            amount = Decimal(str(row["cost"])).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP,
            )
            activity_batch.append(
                {
                    "activity_id": row["id"],
                    "normalized_cost": float(amount),
                }
            )

            if amount > 0:
                transaction_batch.append(
                    {
                        "id": uuid4(),
                        "farm_id": row["farm_id"],
                        "created_by_id": row["owner_id"],
                        "transaction_type": "expense",
                        "category": ACTIVITY_CATEGORIES.get(
                            row["activity_type"],
                            "other_expense",
                        ),
                        "amount": amount,
                        "currency_code": "KES",
                        "transaction_date": row["activity_date"],
                        "description": f"Farm activity: {row['title']}",
                        "source_activity_id": row["id"],
                        "created_at": row["created_at"],
                        "updated_at": row["updated_at"],
                    }
                )

        if transaction_batch:
            connection.execute(transactions.insert(), transaction_batch)
        connection.execute(
            activities.update()
            .where(activities.c.id == sa.bindparam("activity_id"))
            .values(cost=sa.bindparam("normalized_cost")),
            activity_batch,
        )
        last_activity_id = rows[-1]["id"]


def downgrade() -> None:
    """Remove activity-linked expense records and their relationship."""
    connection = op.get_bind()
    connection.execute(
        sa.text(
            "DELETE FROM financial_transactions "
            "WHERE source_activity_id IS NOT NULL"
        )
    )
    with op.batch_alter_table("financial_transactions") as batch_op:
        batch_op.drop_constraint(
            "uq_financial_transactions_source_activity_id",
            type_="unique",
        )
        batch_op.drop_constraint(
            "fk_financial_transactions_source_activity_id_farm_activities",
            type_="foreignkey",
        )
        batch_op.drop_column("source_activity_id")
