"""link inventory receipts to expenses

Revision ID: e05b5e9cbfdd
Revises: e284f958de8c
Create Date: 2026-12-06 11:33:18.235440

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e05b5e9cbfdd'
down_revision: Union[str, Sequence[str], None] = 'e284f958de8c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Store receipt totals and link receipt expenses to inventory entries."""
    op.add_column(
        "inventory_transactions",
        sa.Column("amount", sa.Numeric(precision=14, scale=2), nullable=True),
    )
    op.create_check_constraint(
        "ck_inventory_transactions_amount_nonnegative",
        "inventory_transactions",
        "amount IS NULL OR amount >= 0",
    )
    op.add_column(
        "financial_transactions",
        sa.Column("source_inventory_transaction_id", sa.Uuid(), nullable=True),
    )
    op.create_foreign_key(
        "fk_financial_transactions_source_inventory_transaction_id",
        "financial_transactions",
        "inventory_transactions",
        ["source_inventory_transaction_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_unique_constraint(
        "uq_financial_transactions_source_inventory_transaction_id",
        "financial_transactions",
        ["source_inventory_transaction_id"],
    )


def downgrade() -> None:
    """Remove inventory receipt expense links and stored totals."""
    op.drop_constraint(
        "uq_financial_transactions_source_inventory_transaction_id",
        "financial_transactions",
        type_="unique",
    )
    op.drop_constraint(
        "fk_financial_transactions_source_inventory_transaction_id",
        "financial_transactions",
        type_="foreignkey",
    )
    op.drop_column(
        "financial_transactions",
        "source_inventory_transaction_id",
    )
    op.drop_constraint(
        "ck_inventory_transactions_amount_nonnegative",
        "inventory_transactions",
        type_="check",
    )
    op.drop_column("inventory_transactions", "amount")
