from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)


class RefreshTokenRequest(BaseModel):
    """Request body for refreshing authentication."""

    refresh_token: str = Field(min_length=1)


class RegisterRequest(BaseModel):
    """Request body for user registration"""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    first_name: str = Field(min_length=1, max_length=128)
    last_name: str = Field(min_length=1, max_length=128)


class UserProfileUpdateRequest(BaseModel):
    """Editable fields for the authenticated user's profile."""

    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)

    @field_validator("first_name", "last_name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Name cannot be blank.")
        return normalized


class PasswordChangeRequest(BaseModel):
    """Request body for changing an authenticated user's password."""

    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)

    @model_validator(mode="after")
    def ensure_password_changes(self) -> "PasswordChangeRequest":
        if self.current_password == self.new_password:
            raise ValueError("New password must be different.")
        return self


class TotpSetupRequest(BaseModel):
    """Request body for starting authenticator setup."""

    current_password: str = Field(min_length=1, max_length=128)


class TotpCodeRequest(BaseModel):
    """Request body for confirming an authenticator code."""

    code: str = Field(pattern=r"^\d{6}$")


class TotpDisableRequest(TotpCodeRequest):
    """Request body for disabling two-factor authentication."""

    current_password: str = Field(min_length=1, max_length=128)


class TotpSetupResponse(BaseModel):
    """Authenticator enrollment details shown once during setup."""

    secret: str
    provisioning_uri: str


class UserResponse(BaseModel):
    """Public representation of a user"""

    model_config = ConfigDict(from_attributes=True)
    id: UUID
    email: EmailStr
    first_name: str
    last_name: str
    is_active: bool
    totp_enabled: bool

    @field_validator("totp_enabled", mode="before")
    @classmethod
    def default_totp_status(cls, value: bool | None) -> bool:
        return value is True


class TokenResponse(BaseModel):
    """Authentication token response"""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginResponse(BaseModel):
    """Login tokens or a request for the user's authenticator code."""

    mfa_required: bool = False
    access_token: str | None = None
    refresh_token: str | None = None
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    """Request body for user login."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
    totp_code: str | None = Field(default=None, pattern=r"^\d{6}$")
