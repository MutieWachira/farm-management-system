"""add TOTP authenticator support

Revision ID: 3f8c1a2d4b60
Revises: c61d9c0e42a1
Create Date: 2026-12-08

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "3f8c1a2d4b60"
down_revision: str | Sequence[str] | None = "c61d9c0e42a1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "totp_enabled",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )
    op.add_column(
        "users",
        sa.Column("totp_secret_encrypted", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "users",
        sa.Column(
            "totp_pending_secret_encrypted",
            sa.String(length=255),
            nullable=True,
        ),
    )
    op.alter_column("users", "totp_enabled", server_default=None)


def downgrade() -> None:
    op.drop_column("users", "totp_pending_secret_encrypted")
    op.drop_column("users", "totp_secret_encrypted")
    op.drop_column("users", "totp_enabled")
