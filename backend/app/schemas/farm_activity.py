from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    field_validator,
)
from pydantic import (
    Field as PydanticField,
)

from app.models.farm_activity import ActivityType


def validate_cost_precision(value: float | None) -> float | None:
    if value is not None and Decimal(str(value)).as_tuple().exponent < -2:
        raise ValueError("Cost cannot have more than two decimal places.")

    return value


class FarmActivityCreate(BaseModel):
    field_id: UUID | None = None
    crop_id: UUID | None = None
    activity_type: ActivityType
    activity_date: date
    title: str = PydanticField(min_length=2, max_length=150,)
    description: str | None = PydanticField(default=None, max_length=5000,)
    quantity: float | None = PydanticField(default=None, gt=0, le=1000000000,)
    unit: str | None = PydanticField(default=None, max_length=50,)
    cost: float | None = PydanticField(
        default=None,
        ge=0,
        le=1000000000,
        allow_inf_nan=False,
    )
    reference: str | None = PydanticField(default=None, max_length=150)

    @field_validator("cost")
    @classmethod
    def cost_uses_currency_precision(
        cls,
        value: float | None,
    ) -> float | None:
        return validate_cost_precision(value)

    @field_validator("reference")
    @classmethod
    def normalize_reference(cls, value: str | None) -> str | None:
        if value is None:
            return None

        return value.strip() or None


class FarmActivityUpdate(BaseModel):
    field_id: UUID | None
    crop_id: UUID | None
    activity_type: ActivityType | None = None
    activity_date: date | None = None
    title: str | None = PydanticField(
        default=None,
        min_length=2,
        max_length=150,
    )
    description: str | None = PydanticField(
        default=None,
        max_length=5000,
    )
    quantity: float | None = PydanticField(
        default=None,
        gt=0,
        le=1000000000,
    )
    unit: str | None = PydanticField(
        default=None,
        max_length=50,
    )
    cost: float | None = PydanticField(
        default=None,
        ge=0,
        le=1000000000,
        allow_inf_nan=False,
    )
    reference: str | None = PydanticField(
        default=None,
        max_length=150,
    )

    @field_validator("cost")
    @classmethod
    def cost_uses_currency_precision(
        cls,
        value: float | None,
    ) -> float | None:
        return validate_cost_precision(value)

    @field_validator("reference")
    @classmethod
    def normalize_reference(cls, value: str | None) -> str | None:
        if value is None:
            return None

        return value.strip() or None


class FarmActivityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    farm_id: UUID
    field_id: UUID | None
    crop_id: UUID | None
    activity_type: ActivityType
    activity_date: date
    title: str
    description: str | None
    quantity: float | None
    unit: str | None  
    cost: float | None
    reference: str | None
    created_at: datetime
    updated_at: datetime  
