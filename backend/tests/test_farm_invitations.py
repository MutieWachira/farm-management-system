from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.api.farm_invitations import _require_manager
from app.core.enums import FarmRole
from app.db.base import Base
from app.models.farm import Farm
from app.models.farm_invitation import FarmInvitation
from app.models.farm_membership import FarmMembership
from app.models.user import User
from app.services.farm_invitation_service import FarmInvitationService


@pytest.fixture
def farm_context():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        owner = User(
            email="owner@example.com",
            password_hash="hash",
            first_name="Farm",
            last_name="Owner",
        )
        invitee = User(
            email="invitee@example.com",
            password_hash="hash",
            first_name="Farm",
            last_name="Invitee",
        )
        outsider = User(
            email="outsider@example.com",
            password_hash="hash",
            first_name="Farm",
            last_name="Outsider",
        )
        session.add_all([owner, invitee, outsider])
        session.flush()

        farm = Farm(owner_id=owner.id, name="Test Farm", location="Test")
        session.add(farm)
        session.flush()
        session.add(
            FarmMembership(
                farm_id=farm.id,
                user_id=owner.id,
                role=FarmRole.OWNER,
            )
        )
        session.commit()

        yield session, farm, owner, invitee, outsider

    Base.metadata.drop_all(engine)
    engine.dispose()


def test_invitation_is_hashed_email_bound_and_single_use(farm_context) -> None:
    session, farm, _, invitee, outsider = farm_context
    invitation, token = FarmInvitationService(session).create(
        farm.id,
        "  INVITEE@example.com ",
        FarmRole.WORKER,
    )

    assert invitation.email == invitee.email
    assert invitation.token_hash != token
    assert len(invitation.token_hash) == 64

    with pytest.raises(HTTPException) as mismatch:
        FarmInvitationService(session).accept(farm.id, token, outsider)
    assert mismatch.value.status_code == 403

    accepted = FarmInvitationService(session).accept(farm.id, token, invitee)
    assert accepted.accepted_at is not None
    membership = session.query(FarmMembership).filter_by(
        farm_id=farm.id,
        user_id=invitee.id,
    ).one()
    assert membership.role is FarmRole.WORKER

    with pytest.raises(HTTPException) as replay:
        FarmInvitationService(session).accept(farm.id, token, invitee)
    assert replay.value.status_code == 409


def test_expired_invitation_cannot_be_accepted(farm_context) -> None:
    session, farm, _, invitee, _ = farm_context
    invitation, token = FarmInvitationService(session).create(
        farm.id,
        invitee.email,
        FarmRole.VIEWER,
    )
    invitation.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
    session.commit()

    with pytest.raises(HTTPException) as expired:
        FarmInvitationService(session).accept(farm.id, token, invitee)
    assert expired.value.status_code == 410


def test_only_farm_managers_can_create_invitations(farm_context) -> None:
    session, farm, owner, invitee, outsider = farm_context

    _require_manager(farm.id, owner, session)

    with pytest.raises(HTTPException) as forbidden:
        _require_manager(farm.id, outsider, session)
    assert forbidden.value.status_code == 403

    session.add(
        FarmMembership(
            farm_id=farm.id,
            user_id=invitee.id,
            role=FarmRole.WORKER,
        )
    )
    session.commit()
    with pytest.raises(HTTPException) as worker_forbidden:
        _require_manager(farm.id, invitee, session)
    assert worker_forbidden.value.status_code == 403


def test_invitation_cannot_grant_owner_role(farm_context) -> None:
    session, farm, _, invitee, _ = farm_context

    with pytest.raises(HTTPException) as invalid_role:
        FarmInvitationService(session).create(
            farm.id,
            invitee.email,
            FarmRole.OWNER,
        )
    assert invalid_role.value.status_code == 400


def test_invitation_cannot_be_accepted_from_another_farm(farm_context) -> None:
    session, farm, _, invitee, _ = farm_context
    _, token = FarmInvitationService(session).create(
        farm.id,
        invitee.email,
        FarmRole.VIEWER,
    )

    with pytest.raises(HTTPException) as wrong_farm:
        FarmInvitationService(session).accept(
            uuid4(),
            token,
            invitee,
        )
    assert wrong_farm.value.status_code == 404

    assert session.query(FarmInvitation).filter_by(farm_id=farm.id).one().accepted_at is None
