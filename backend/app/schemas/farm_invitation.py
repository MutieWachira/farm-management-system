from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.enums import FarmRole


class FarmInvitationCreate(BaseModel):
    email: EmailStr
    role: FarmRole = FarmRole.VIEWER


class FarmInvitationAccept(BaseModel):
    token: str = Field(min_length=32, max_length=128)


class FarmInvitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    farm_id: UUID
    email: EmailStr
    role: FarmRole
    created_at: datetime
    expires_at: datetime


class FarmInvitationCreatedResponse(FarmInvitationResponse):
    invitation_token: str


class FarmInvitationAcceptedResponse(BaseModel):
    farm_id: UUID
    role: FarmRole
