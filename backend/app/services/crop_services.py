from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.crop import Crop, CropStatus
from app.models.field import Field, FieldStatus
from app.repositories.crop_repository import CropRepository
from app.schemas.crop import CropCreate, CropUpdate


class CropService:
    """Business logic for crop management."""

    def __init__(self, session: Session):
        self.session = session
        self.crops = CropRepository(session)

    def create(
        self,
        field: Field,
        data: CropCreate,
    ) -> Crop:
        if field.status == FieldStatus.FALLOW:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Crops cannot be planted in a fallow field.",
            )

        crop = self.crops.create(
            field_id=field.id,
            data=data,
        )

        self.session.commit()
        self.session.refresh(crop)

        return crop

    def update(
        self,
        crop: Crop,
        field: Field,
        data: CropUpdate,
    ) -> Crop:
        changes = data.model_dump(exclude_unset=True)
        for date_field in (
            "planting_date",
            "expected_harvest_date",
            "actual_harvest_date",
        ):
            updated_date = changes.get(date_field)
            if (
                updated_date is not None
                and updated_date < datetime.now(timezone.utc).date()
                and updated_date != getattr(crop, date_field)
            ):
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"{date_field.replace('_', ' ').capitalize()} cannot be in the past.",
                )

        activating_crop = changes.get("status") in {
            CropStatus.PLANTED,
            CropStatus.GROWING,
        } and crop.status not in {
            CropStatus.PLANTED,
            CropStatus.GROWING,
        }
        adding_planting_date = (
            changes.get("planting_date") is not None
            and changes.get("planting_date") != crop.planting_date
        )

        if (
            field.status == FieldStatus.FALLOW
            and (activating_crop or adding_planting_date)
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Crops cannot be planted in a fallow field.",
            )

        crop = self.crops.update(
            crop=crop,
            data=data,
        )

        self.session.commit()
        self.session.refresh(crop)

        return crop

    def delete(
        self,
        crop: Crop,
    ) -> None:
        self.crops.delete(crop)

        self.session.commit()