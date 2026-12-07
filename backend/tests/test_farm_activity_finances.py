from datetime import date
from decimal import Decimal

import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.db.base import Base
from app.models.farm import Farm
from app.models.farm_activity import ActivityType
from app.models.financial_transaction import FinancialTransaction
from app.models.user import User
from app.schemas.farm_activity import (
    FarmActivityCreate,
    FarmActivityResponse,
    FarmActivityUpdate,
)
from app.schemas.financial_transaction import (
    FinancialTransactionRead,
    FinancialTransactionUpdate,
)
from app.services.farm_activity_service import FarmActivityService
from app.services.financial_transaction_service import (
    FinancialTransactionService,
)


@pytest.fixture
def session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        yield db

    Base.metadata.drop_all(engine)
    engine.dispose()


def create_farm(session: Session) -> tuple[User, Farm]:
    user = User(
        email="activity-cost@example.com",
        password_hash="not-used",
        first_name="Farm",
        last_name="Owner",
    )
    session.add(user)
    session.flush()

    farm = Farm(
        owner_id=user.id,
        name="Activity Cost Farm",
        location="Test",
    )
    session.add(farm)
    session.commit()

    return user, farm


def test_activity_cost_is_synced_to_ledger_and_removed_when_cleared(
    session: Session,
) -> None:
    user, farm = create_farm(session)
    service = FarmActivityService(session)

    activity = service.create(
        farm_id=farm.id,
        created_by_id=user.id,
        data=FarmActivityCreate(
            activity_type=ActivityType.FERTILIZATION,
            activity_date=date(2026, 12, 1),
            title="Fertilize east field",
            cost=1250.50,
            reference=" FERT-2026-001 ",
        ),
    )
    expense = session.scalar(
        select(FinancialTransaction).where(
            FinancialTransaction.source_activity_id == activity.id,
        )
    )

    assert expense is not None
    assert expense.farm_id == farm.id
    assert expense.created_by_id == user.id
    assert expense.transaction_type == "expense"
    assert expense.category == "fertilizer"
    assert expense.amount == Decimal("1250.50")
    assert expense.transaction_date == date(2026, 12, 1)
    assert activity.reference == "FERT-2026-001"
    assert expense.reference == "FERT-2026-001"
    assert FarmActivityResponse.model_validate(activity).reference == (
        "FERT-2026-001"
    )

    service.update(
        activity=activity,
        created_by_id=user.id,
        data=FarmActivityUpdate(
            field_id=None,
            crop_id=None,
            activity_type=ActivityType.IRRIGATION,
            activity_date=date(2026, 12, 2),
            title="Updated east-field irrigation",
            cost=Decimal("950.25"),
            reference="IRR-2026-002",
        ),
    )
    session.refresh(expense)
    assert expense.amount == Decimal("950.25")
    assert expense.category == "irrigation"
    assert expense.transaction_date == date(2026, 12, 2)
    assert expense.description == "Farm activity: Updated east-field irrigation"
    assert expense.reference == "IRR-2026-002"
    assert activity.reference == "IRR-2026-002"
    assert FarmActivityResponse.model_validate(activity).reference == (
        "IRR-2026-002"
    )
    assert (
        FinancialTransactionRead.model_validate(expense).source_activity_id
        == activity.id
    )

    service.update(
        activity=activity,
        created_by_id=user.id,
        data=FarmActivityUpdate(
            field_id=None,
            crop_id=None,
            cost=None,
        ),
    )
    assert session.scalar(
        select(FinancialTransaction).where(
            FinancialTransaction.source_activity_id == activity.id,
        )
    ) is None

    activity = service.create(
        farm_id=farm.id,
        created_by_id=user.id,
        data=FarmActivityCreate(
            activity_type=ActivityType.OTHER,
            activity_date=date(2026, 12, 3),
            title="Remove recorded activity",
            cost=5,
        ),
    )
    service.delete(activity)
    assert session.scalar(
        select(FinancialTransaction).where(
            FinancialTransaction.source_activity_id == activity.id,
        )
    ) is None


def test_activity_linked_expenses_cannot_be_edited_or_deleted(
    session: Session,
) -> None:
    user, farm = create_farm(session)
    activity = FarmActivityService(session).create(
        farm_id=farm.id,
        created_by_id=user.id,
        data=FarmActivityCreate(
            activity_type=ActivityType.IRRIGATION,
            activity_date=date(2026, 12, 1),
            title="Irrigate north field",
            cost=10,
        ),
    )
    expense = session.scalar(
        select(FinancialTransaction).where(
            FinancialTransaction.source_activity_id == activity.id,
        )
    )
    assert expense is not None
    service = FinancialTransactionService(session)

    with pytest.raises(HTTPException) as update_error:
        service.update(
            farm_id=farm.id,
            transaction_id=expense.id,
            data=FinancialTransactionUpdate(amount=Decimal(20)),
        )
    assert update_error.value.status_code == 409

    with pytest.raises(HTTPException) as delete_error:
        service.delete(
            farm_id=farm.id,
            transaction_id=expense.id,
        )
    assert delete_error.value.status_code == 409


def test_activity_cost_rejects_sub_cent_precision() -> None:
    with pytest.raises(ValidationError):
        FarmActivityCreate(
            activity_type=ActivityType.PLANTING,
            activity_date=date(2026, 12, 1),
            title="Plant seed",
            cost=10.001,
        )


def test_activity_reference_is_trimmed_and_limited() -> None:
    activity = FarmActivityCreate(
        activity_type=ActivityType.PLANTING,
        activity_date=date(2026, 12, 1),
        title="Plant seed",
        reference="  SEED-001  ",
    )
    assert activity.reference == "SEED-001"

    with pytest.raises(ValidationError):
        FarmActivityCreate(
            activity_type=ActivityType.PLANTING,
            activity_date=date(2026, 12, 1),
            title="Plant seed",
            reference="x" * 151,
        )
