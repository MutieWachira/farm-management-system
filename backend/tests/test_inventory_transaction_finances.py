from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.db.base import Base
from app.models.farm import Farm
from app.models.financial_transaction import FinancialTransaction
from app.models.inventory_item import InventoryItem
from app.models.inventory_transaction import InventoryMovementType
from app.models.user import User
from app.schemas.financial_transaction import FinancialTransactionRead
from app.schemas.inventory_transaction import (
    InventoryTransactionCreate,
    InventoryTransactionResponse,
)
from app.services.inventory_transaction_service import (
    InventoryTransactionService,
)


@pytest.fixture
def session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        yield db

    Base.metadata.drop_all(engine)
    engine.dispose()


def create_inventory(session: Session) -> tuple[User, Farm, InventoryItem]:
    user = User(
        email="inventory-expense@example.com",
        password_hash="not-used",
        first_name="Farm",
        last_name="Owner",
    )
    session.add(user)
    session.flush()

    farm = Farm(
        owner_id=user.id,
        name="Inventory Expense Farm",
        location="Test",
    )
    session.add(farm)
    session.flush()

    item = InventoryItem(
        farm_id=farm.id,
        name="Maize seeds",
        category="Seeds",
        unit="kg",
        current_stock=Decimal("0"),
        reorder_level=Decimal("0"),
    )
    session.add(item)
    session.commit()

    return user, farm, item


def test_received_inventory_creates_linked_expense(
    session: Session,
) -> None:
    user, farm, item = create_inventory(session)

    transaction = InventoryTransactionService(session).create(
        farm_id=farm.id,
        item_id=item.id,
        created_by_id=user.id,
        data=InventoryTransactionCreate(
            movement_type=InventoryMovementType.RECEIVED,
            quantity=Decimal("12.500"),
            amount=Decimal("3750.00"),
            transaction_date=date(2026, 12, 6),
            reference="SEED-INV-12",
        ),
    )

    expense = session.scalar(
        select(FinancialTransaction).where(
            FinancialTransaction.source_inventory_transaction_id
            == transaction.id,
        )
    )

    assert transaction.amount == Decimal("3750.00")
    assert (
        InventoryTransactionResponse.model_validate(transaction).amount
        == Decimal("3750.00")
    )
    assert expense is not None
    assert expense.created_by_id == user.id
    assert expense.transaction_type == "expense"
    assert expense.category == "seeds"
    assert expense.amount == Decimal("3750.00")
    assert (
        FinancialTransactionRead.model_validate(expense)
        .source_inventory_transaction_id
        == transaction.id
    )
    assert expense.transaction_date == date(2026, 12, 6)
    assert expense.reference == "SEED-INV-12"
    assert expense.description == "Inventory receipt: Maize seeds (12.500 kg)"


def test_stock_adjustment_does_not_create_expense(
    session: Session,
) -> None:
    user, farm, item = create_inventory(session)

    InventoryTransactionService(session).create(
        farm_id=farm.id,
        item_id=item.id,
        created_by_id=user.id,
        data=InventoryTransactionCreate(
            movement_type=InventoryMovementType.ADJUSTMENT_IN,
            quantity=Decimal("5"),
            amount=Decimal("250"),
        ),
    )

    assert session.scalar(select(FinancialTransaction.id)) is None
