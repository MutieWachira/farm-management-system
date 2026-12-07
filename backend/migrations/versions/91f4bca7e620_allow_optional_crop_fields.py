"""Allow optional crop fields to be null.

Revision ID: 91f4bca7e620
Revises: 481d2deaaa89
Create Date: 2026-12-05
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "91f4bca7e620"
down_revision: str | Sequence[str] | None = "481d2deaaa89"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Make optional crop columns nullable."""

    op.alter_column(
        "crops",
        "planting_date",
        existing_type=sa.Date(),
        nullable=True,
    )
    op.alter_column(
        "crops",
        "expected_harvest_date",
        existing_type=sa.Date(),
        nullable=True,
    )
    op.alter_column(
        "crops",
        "actual_harvest_date",
        existing_type=sa.Date(),
        nullable=True,
    )
    op.alter_column(
        "crops",
        "area_hectares",
        existing_type=sa.Float(),
        nullable=True,
    )
    op.alter_column(
        "crops",
        "expected_yield",
        existing_type=sa.Float(),
        nullable=True,
    )


def downgrade() -> None:
    """Restore the previous non-null constraints."""

    op.alter_column(
        "crops",
        "expected_yield",
        existing_type=sa.Float(),
        nullable=False,
    )
    op.alter_column(
        "crops",
        "area_hectares",
        existing_type=sa.Float(),
        nullable=False,
    )
    op.alter_column(
        "crops",
        "actual_harvest_date",
        existing_type=sa.Date(),
        nullable=False,
    )
    op.alter_column(
        "crops",
        "expected_harvest_date",
        existing_type=sa.Date(),
        nullable=False,
    )
    op.alter_column(
        "crops",
        "planting_date",
        existing_type=sa.Date(),
        nullable=False,
    )
