"""add farm activity reference

Revision ID: e284f958de8c
Revises: 0a84d421c6fb
Create Date: 2026-12-06 11:05:52.706312

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e284f958de8c'
down_revision: Union[str, Sequence[str], None] = '0a84d421c6fb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add an optional reference to farm activities."""
    op.add_column(
        "farm_activities",
        sa.Column("reference", sa.String(length=150), nullable=True),
    )


def downgrade() -> None:
    """Remove the farm activity reference."""
    op.drop_column("farm_activities", "reference")
