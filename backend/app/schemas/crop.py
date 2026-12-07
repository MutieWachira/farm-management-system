from datetime import date, datetime, timezone
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    field_validator,
    model_validator,
)
from pydantic import (
    Field as PydanticField,
)

from app.models.crop import CropStatus


def validate_crop_dates(
    planting_date: date | None,
    expected_harvest_date: date | None,
    actual_harvest_date: date | None,
) -> None:
    if (
        planting_date
        and expected_harvest_date
        and expected_harvest_date < planting_date
    ):
        raise ValueError(
            "Expected harvest date cannot be before the planting date."
        )

    if (
        planting_date
        and actual_harvest_date
        and actual_harvest_date < planting_date
    ):
        raise ValueError(
            "Actual harvest date cannot be before the planting date."
        )


def validate_not_past(value: date | None) -> date | None:
    if value is not None and value < datetime.now(timezone.utc).date():
        raise ValueError("Crop dates cannot be in the past.")

    return value


class CropCreate(BaseModel):
    """Data required to create a crop."""

    name: str = PydanticField(
        min_length=2,
        max_length=150,
    )

    variety: str | None = PydanticField(
        default=None,
        max_length=150,
    )

    planting_date: date | None = None

    expected_harvest_date: date | None = None

    actual_harvest_date: date | None = None

    status: CropStatus = CropStatus.PLANNED

    area_hectares: float | None = PydanticField(
        default=None,
        gt=0,
        le=1_000_000,
    )

    expected_yield: float | None = PydanticField(
        default=None,
        gt=0,
        le=1_000_000_000,
    )

    notes: str | None = PydanticField(
        default=None,
        max_length=5000,
    )

    @field_validator(
        "planting_date",
        "expected_harvest_date",
        "actual_harvest_date",
    )
    @classmethod
    def dates_must_not_be_in_the_past(
        cls,
        value: date | None,
    ) -> date | None:
        return validate_not_past(value)

    @model_validator(mode="after")
    def validate_timeline(self) -> "CropCreate":
        validate_crop_dates(
            self.planting_date,
            self.expected_harvest_date,
            self.actual_harvest_date,
        )
        return self


class CropUpdate(BaseModel):
    """Data that can be changed on an existing crop."""

    name: str | None = PydanticField(
        default=None,
        min_length=2,
        max_length=150,
    )

    variety: str | None = PydanticField(
        default=None,
        max_length=150,
    )

    planting_date: date | None = None

    expected_harvest_date: date | None = None

    actual_harvest_date: date | None = None

    status: CropStatus | None = None

    area_hectares: float | None = PydanticField(
        default=None,
        gt=0,
        le=1_000_000,
    )

    expected_yield: float | None = PydanticField(
        default=None,
        gt=0,
        le=1_000_000_000,
    )

    notes: str | None = PydanticField(
        default=None,
        max_length=5000,
    )

    @model_validator(mode="after")
    def validate_timeline(self) -> "CropUpdate":
        validate_crop_dates(
            self.planting_date,
            self.expected_harvest_date,
            self.actual_harvest_date,
        )
        return self


class CropResponse(BaseModel):
    """Crop returned by the API."""

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: UUID
    field_id: UUID
    name: str
    variety: str | None
    planting_date: date | None
    expected_harvest_date: date | None
    actual_harvest_date: date | None
    status: CropStatus
    area_hectares: float | None
    expected_yield: float | None
    notes: str | None
    created_at: datetime
    updated_at: datetime