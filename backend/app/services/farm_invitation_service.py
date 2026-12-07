import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.enums import FarmRole
from app.models.farm_invitation import FarmInvitation
from app.models.farm_membership import FarmMembership
from app.models.user import User


class FarmInvitationService:
    """Create, revoke, and accept secure farm invitations."""

    invitation_lifetime = timedelta(days=7)

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(
        self,
        farm_id: UUID,
        email: str,
        role: FarmRole,
    ) -> tuple[FarmInvitation, str]:
        normalized_email = email.strip().casefold()
        if role is FarmRole.OWNER:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A farm invitation cannot grant the owner role.",
            )

        invited_user = self.session.scalar(
            select(User).where(func.lower(User.email) == normalized_email)
        )
        if invited_user is not None:
            existing_membership = self.session.scalar(
                select(FarmMembership).where(
                    FarmMembership.farm_id == farm_id,
                    FarmMembership.user_id == invited_user.id,
                )
            )
            if existing_membership is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="This user is already a member of the farm.",
                )

        invitation = self.session.scalar(
            select(FarmInvitation)
            .where(
                FarmInvitation.farm_id == farm_id,
                FarmInvitation.email == normalized_email,
            )
            .with_for_update()
        )
        token = secrets.token_urlsafe(32)
        now = datetime.now(timezone.utc)

        if invitation is None:
            invitation = FarmInvitation(
                farm_id=farm_id,
                email=normalized_email,
                role=role,
                token_hash=self._hash_token(token),
                expires_at=now + self.invitation_lifetime,
            )
            self.session.add(invitation)
        else:
            invitation.role = role
            invitation.token_hash = self._hash_token(token)
            invitation.expires_at = now + self.invitation_lifetime
            invitation.accepted_at = None
            invitation.revoked_at = None

        try:
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An invitation for this email was created concurrently. Please retry.",
            ) from exc

        self.session.refresh(invitation)
        return invitation, token

    def list_pending(self, farm_id: UUID) -> list[FarmInvitation]:
        now = datetime.now(timezone.utc)
        return list(
            self.session.scalars(
                select(FarmInvitation)
                .where(
                    FarmInvitation.farm_id == farm_id,
                    FarmInvitation.accepted_at.is_(None),
                    FarmInvitation.revoked_at.is_(None),
                    FarmInvitation.expires_at > now,
                )
                .order_by(FarmInvitation.created_at.desc())
            ).all()
        )

    def revoke(self, farm_id: UUID, invitation_id: UUID) -> None:
        invitation = self.session.scalar(
            select(FarmInvitation)
            .where(
                FarmInvitation.id == invitation_id,
                FarmInvitation.farm_id == farm_id,
            )
            .with_for_update()
        )
        if invitation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Invitation not found.",
            )
        if invitation.accepted_at is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An accepted invitation cannot be revoked.",
            )
        if invitation.revoked_at is None:
            invitation.revoked_at = datetime.now(timezone.utc)
            self.session.commit()

    def accept(
        self,
        farm_id: UUID,
        token: str,
        user: User,
    ) -> FarmInvitation:
        invitation = self.session.scalar(
            select(FarmInvitation)
            .where(
                FarmInvitation.farm_id == farm_id,
                FarmInvitation.token_hash == self._hash_token(token),
            )
            .with_for_update()
        )
        if invitation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Invitation not found or no longer valid.",
            )
        if invitation.accepted_at is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This invitation has already been accepted.",
            )
        if invitation.revoked_at is not None:
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="This invitation has been revoked.",
            )

        expires_at = invitation.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="This invitation has expired.",
            )
        if user.email.strip().casefold() != invitation.email:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Sign in with the email address this invitation was sent to.",
            )

        existing_membership = self.session.scalar(
            select(FarmMembership).where(
                FarmMembership.farm_id == invitation.farm_id,
                FarmMembership.user_id == user.id,
            )
        )
        if existing_membership is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You are already a member of this farm.",
            )

        self.session.add(
            FarmMembership(
                farm_id=invitation.farm_id,
                user_id=user.id,
                role=invitation.role,
            )
        )
        invitation.accepted_at = datetime.now(timezone.utc)
        try:
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This invitation has already been used.",
            ) from exc

        return invitation

    @staticmethod
    def _hash_token(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()
