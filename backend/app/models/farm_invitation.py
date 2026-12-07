from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import FarmRole
from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.farm import Farm


class FarmInvitation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Single-use, expiring invitation for a farm membership."""

    __tablename__ = "farm_invitations"
    __table_args__ = (
        UniqueConstraint(
            "farm_id",
            "email",
            name="uq_farm_invitations_farm_email",
        ),
        UniqueConstraint(
            "token_hash",
            name="uq_farm_invitations_token_hash",
        ),
    )

    farm_id: Mapped[UUID] = mapped_column(
        ForeignKey("farms.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[FarmRole] = mapped_column(
        Enum(FarmRole, name="farm_role", native_enum=True),
        nullable=False,
    )
    token_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    accepted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    farm: Mapped["Farm"] = relationship()
