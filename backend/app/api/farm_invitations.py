"""Farm invitation endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.enums import FarmRole
from app.db.session import get_db
from app.models.farm import Farm
from app.models.farm_membership import FarmMembership
from app.models.user import User
from app.schemas.farm_invitation import (
    FarmInvitationAccept,
    FarmInvitationAcceptedResponse,
    FarmInvitationCreate,
    FarmInvitationCreatedResponse,
    FarmInvitationResponse,
)
from app.services.farm_invitation_service import FarmInvitationService

router = APIRouter(
    prefix="/api/v1/farms/{farm_id}/invitations",
    tags=["Farm Invitations"],
)

_MANAGER_ROLES = {FarmRole.OWNER, FarmRole.ADMIN, FarmRole.MANAGER}


def _require_manager(farm_id: UUID, user: User, session: Session) -> None:
    if session.get(Farm, farm_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farm not found.",
        )
    membership = session.scalar(
        select(FarmMembership).where(
            FarmMembership.farm_id == farm_id,
            FarmMembership.user_id == user.id,
        )
    )
    if membership is None or membership.role not in _MANAGER_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to manage farm invitations.",
        )


@router.post(
    "",
    response_model=FarmInvitationCreatedResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_farm_invitation(
    farm_id: UUID,
    data: FarmInvitationCreate,
    session: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FarmInvitationCreatedResponse:
    _require_manager(farm_id, current_user, session)
    invitation, token = FarmInvitationService(session).create(
        farm_id,
        str(data.email),
        data.role,
    )
    return FarmInvitationCreatedResponse(
        id=invitation.id,
        farm_id=invitation.farm_id,
        email=invitation.email,
        role=invitation.role,
        created_at=invitation.created_at,
        expires_at=invitation.expires_at,
        invitation_token=token,
    )


@router.get("", response_model=list[FarmInvitationResponse])
def list_farm_invitations(
    farm_id: UUID,
    session: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[FarmInvitationResponse]:
    _require_manager(farm_id, current_user, session)
    return FarmInvitationService(session).list_pending(farm_id)


@router.delete("/{invitation_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_farm_invitation(
    farm_id: UUID,
    invitation_id: UUID,
    session: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    _require_manager(farm_id, current_user, session)
    FarmInvitationService(session).revoke(farm_id, invitation_id)


@router.post(
    "/accept",
    response_model=FarmInvitationAcceptedResponse,
)
def accept_farm_invitation(
    farm_id: UUID,
    data: FarmInvitationAccept,
    session: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FarmInvitationAcceptedResponse:
    invitation = FarmInvitationService(session).accept(
        farm_id,
        data.token,
        current_user,
    )
    return FarmInvitationAcceptedResponse(
        farm_id=invitation.farm_id,
        role=invitation.role,
    )
