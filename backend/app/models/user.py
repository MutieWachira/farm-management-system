from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.farm import Farm
    from app.models.farm_membership import FarmMembership


class User(
    UUIDPrimaryKeyMixin,
    TimestampMixin,
    Base,
):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )
    totp_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )
    totp_secret_encrypted: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    totp_pending_secret_encrypted: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    memberships: Mapped[list["FarmMembership"]] = relationship(
        "FarmMembership",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    farms: Mapped[list["Farm"]] = relationship(
    back_populates="owner",
)
