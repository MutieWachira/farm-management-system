from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.farm_activity import ActivityType, FarmActivity
from app.models.financial_transaction import FinancialTransaction
from app.repositories.farm_activity_repository import (
    FarmActivityRepository,
)
from app.schemas.farm_activity import (
    FarmActivityCreate,
    FarmActivityUpdate,
)

ACTIVITY_EXPENSE_CATEGORIES = {
    ActivityType.PLANTING: "seeds",
    ActivityType.IRRIGATION: "irrigation",
    ActivityType.FERTILIZATION: "fertilizer",
    ActivityType.SPRAYING: "pesticides",
    ActivityType.PEST_CONTROL: "pesticides",
    ActivityType.WEEDING: "labour",
    ActivityType.HARVESTING: "labour",
    ActivityType.LAND_PREPARATION: "labour",
    ActivityType.MAINTENANCE: "equipment",
    ActivityType.OTHER: "other_expense",
}


class FarmActivityService:
    def __init__(self, session: Session):
        self.session = session
        self.repository = FarmActivityRepository(session)

    def create(
        self,
        farm_id: UUID,
        data: FarmActivityCreate,
        created_by_id: UUID,
    ) -> FarmActivity:
        try:
            activity = self.repository.create(
                farm_id=farm_id,
                data=data,
            )
            self._sync_expense(activity, created_by_id)
            self.session.commit()
            self.session.refresh(activity)
        except SQLAlchemyError:
            self.session.rollback()
            raise

        return activity

    def update(
        self,
        activity: FarmActivity,
        data: FarmActivityUpdate,
        created_by_id: UUID,
    ) -> FarmActivity:
        try:
            activity = self.repository.update(
                activity=activity,
                data=data,
            )
            self._sync_expense(activity, created_by_id)
            self.session.commit()
            self.session.refresh(activity)
        except SQLAlchemyError:
            self.session.rollback()
            raise

        return activity

    def delete(
        self,
        activity: FarmActivity,
    ) -> None:
        try:
            self._delete_linked_expense(activity.id)
            self.repository.delete(activity)
            self.session.commit()
        except SQLAlchemyError:
            self.session.rollback()
            raise

    def _sync_expense(
        self,
        activity: FarmActivity,
        created_by_id: UUID,
    ) -> None:
        expense = self.session.scalar(
            select(FinancialTransaction).where(
                FinancialTransaction.source_activity_id == activity.id,
            )
        )

        if activity.cost is None or activity.cost == 0:
            if expense is not None:
                self.session.delete(expense)
            return

        amount = Decimal(str(activity.cost)).quantize(Decimal("0.01"))
        changes = {
            "transaction_type": "expense",
            "category": ACTIVITY_EXPENSE_CATEGORIES[activity.activity_type],
            "amount": amount,
            "currency_code": "KES",
            "transaction_date": activity.activity_date,
            "description": f"Farm activity: {activity.title}",
            "reference": activity.reference,
        }

        if expense is None:
            self.session.add(
                FinancialTransaction(
                    farm_id=activity.farm_id,
                    created_by_id=created_by_id,
                    source_activity_id=activity.id,
                    **changes,
                )
            )
            return

        for field, value in changes.items():
            setattr(expense, field, value)

    def _delete_linked_expense(self, activity_id: UUID) -> None:
        expense = self.session.scalar(
            select(FinancialTransaction).where(
                FinancialTransaction.source_activity_id == activity_id,
            )
        )
        if expense is not None:
            self.session.delete(expense)