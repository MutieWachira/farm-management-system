"""add secure farm invitations

Revision ID: c61d9c0e42a1
Revises: e05b5e9cbfdd
Create Date: 2026-12-06

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "c61d9c0e42a1"
down_revision: Union[str, Sequence[str], None] = "e05b5e9cbfdd"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    farm_role = postgresql.ENUM(
        "OWNER",
        "ADMIN",
        "MANAGER",
        "WORKER",
        "VIEWER",
        name="farm_role",
        create_type=False,
    )
    op.create_table(
        "farm_invitations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("farm_id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("role", farm_role, nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("accepted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["farm_id"],
            ["farms.id"],
            name="fk_farm_invitations_farm_id_farms",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_farm_invitations"),
        sa.UniqueConstraint(
            "farm_id",
            "email",
            name="uq_farm_invitations_farm_email",
        ),
        sa.UniqueConstraint("token_hash", name="uq_farm_invitations_token_hash"),
    )
    op.create_index(
        "ix_farm_invitations_farm_id",
        "farm_invitations",
        ["farm_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_farm_invitations_farm_id", table_name="farm_invitations")
    op.drop_table("farm_invitations")
