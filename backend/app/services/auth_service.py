from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    create_refresh_token_value,
    create_totp_provisioning_uri,
    create_totp_secret,
    decrypt_totp_secret,
    encrypt_totp_secret,
    hash_password,
    hash_token,
    verify_password,
    verify_totp_code,
)
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.repositories.refresh_token_repository import (
    RefreshTokenRepository,
)
from app.repositories.user_repository import UserRepository
from app.schemas.auth import RegisterRequest, UserProfileUpdateRequest


class AuthenticationError(Exception):
    """Raised when authentication fails."""


class MfaRequiredError(AuthenticationError):
    """Raised when a valid password needs a second authentication factor."""


class UserAlreadyExistsError(Exception):
    """Raised when an email is already registered."""


class AuthService:
    """Business logic for authentication."""

    def __init__(self, session: Session) -> None:
        self.users = UserRepository(session)
        self.session = session
        self.refresh_tokens = RefreshTokenRepository(session)

    def register(self, data: RegisterRequest) -> User:
        """Register a new user."""

        email = data.email.lower()

        existing_user = self.users.get_by_email(email)

        if existing_user is not None:
            raise UserAlreadyExistsError("A user with this email already exists.")

        user = User(
            email=email,
            password_hash=hash_password(data.password),
            first_name=data.first_name.strip(),
            last_name=data.last_name.strip(),
        )

        self.users.create(user)
        self.session.commit()

        return user

    def authenticate(
        self,
        email: str,
        password: str,
        totp_code: str | None = None,
    ) -> tuple[str, str]:
        """Authenticate a user and create an access/refresh token pair."""

        user = self.users.get_by_email(email.lower())

        if user is None:
            raise AuthenticationError("Invalid credentials.")

        if not user.is_active:
            raise AuthenticationError("Invalid credentials.")

        if not verify_password(
            password,
            user.password_hash,
        ):
            raise AuthenticationError("Invalid credentials.")

        if user.totp_enabled:
            if not totp_code:
                raise MfaRequiredError("Authenticator code required.")
            if user.totp_secret_encrypted is None:
                raise RuntimeError("Two-factor authentication is misconfigured.")
            secret = decrypt_totp_secret(user.totp_secret_encrypted)
            if not verify_totp_code(secret, totp_code):
                raise AuthenticationError("Invalid credentials.")

        settings = get_settings()

        access_token = create_access_token(str(user.id))

        refresh_token = create_refresh_token_value()

        refresh_record = RefreshToken(
            user_id=user.id,
            token_hash=hash_token(refresh_token),
            expires_at=(
                datetime.now(timezone.utc)
                + timedelta(
                    days=settings.refresh_token_expire_days,
                )
            ),
        )

        self.refresh_tokens.create(refresh_record)

        self.session.commit()

        return access_token, refresh_token

    def begin_totp_setup(
        self,
        user: User,
        current_password: str,
    ) -> tuple[str, str]:
        """Create a pending encrypted secret and return its enrollment details."""
        if not verify_password(current_password, user.password_hash):
            raise AuthenticationError("Current password is incorrect.")
        if user.totp_enabled:
            raise AuthenticationError("Two-factor authentication is already enabled.")

        secret = create_totp_secret()
        user.totp_pending_secret_encrypted = encrypt_totp_secret(secret)
        self.session.commit()
        return secret, create_totp_provisioning_uri(secret, user.email)

    def enable_totp(self, user: User, code: str) -> None:
        """Enable TOTP after proving the authenticator was configured correctly."""
        if user.totp_pending_secret_encrypted is None:
            raise AuthenticationError("Start authenticator setup before enabling it.")

        secret = decrypt_totp_secret(user.totp_pending_secret_encrypted)
        if not verify_totp_code(secret, code):
            raise AuthenticationError("Invalid authenticator code.")

        user.totp_secret_encrypted = user.totp_pending_secret_encrypted
        user.totp_pending_secret_encrypted = None
        user.totp_enabled = True
        self.refresh_tokens.revoke_all_for_user(user.id)
        self.session.commit()

    def disable_totp(
        self,
        user: User,
        current_password: str,
        code: str,
    ) -> None:
        """Disable TOTP only after verifying both existing factors."""
        if not verify_password(current_password, user.password_hash):
            raise AuthenticationError("Current password is incorrect.")
        if not user.totp_enabled or user.totp_secret_encrypted is None:
            raise AuthenticationError("Two-factor authentication is not enabled.")

        secret = decrypt_totp_secret(user.totp_secret_encrypted)
        if not verify_totp_code(secret, code):
            raise AuthenticationError("Invalid authenticator code.")

        user.totp_secret_encrypted = None
        user.totp_pending_secret_encrypted = None
        user.totp_enabled = False
        self.refresh_tokens.revoke_all_for_user(user.id)
        self.session.commit()

    def refresh(
    self,
    refresh_token: str,
) -> tuple[str, str]:
        """Rotate a refresh token and issue a new token pair."""

        token_hash = hash_token(refresh_token)

        stored_token = self.refresh_tokens.get_active(
            token_hash,
        )

        if stored_token is None:
            raise AuthenticationError(
                "Invalid or expired refresh token."
            )

        user = self.users.get_by_id(
            stored_token.user_id,
        )

        if user is None or not user.is_active:
            raise AuthenticationError(
                "Invalid or expired refresh token."
            )

        self.refresh_tokens.revoke(stored_token)

        settings = get_settings()

        new_access_token = create_access_token(
            str(user.id),
        )

        new_refresh_token = create_refresh_token_value()

        new_record = RefreshToken(
            user_id=user.id,
            token_hash=hash_token(new_refresh_token),
            expires_at=(
                datetime.now(timezone.utc)
                + timedelta(
                    days=settings.refresh_token_expire_days,
                )
            ),
        )

        self.refresh_tokens.create(new_record)

        self.session.commit()

        return new_access_token, new_refresh_token

    def logout(self, refresh_token: str) -> None:
        """Revoke a refresh token."""

        token_hash = hash_token(refresh_token)

        stored_token = self.refresh_tokens.get_active(
            token_hash,
        )

        if stored_token is not None:
            self.refresh_tokens.revoke(stored_token)
            self.session.commit()

    def update_profile(
        self,
        user: User,
        data: UserProfileUpdateRequest,
    ) -> User:
        """Update the authenticated user's editable profile fields."""

        user.first_name = data.first_name
        user.last_name = data.last_name
        self.session.commit()
        return user

    def change_password(
        self,
        user: User,
        current_password: str,
        new_password: str,
    ) -> None:
        """Change a user's password and revoke all refresh-token sessions."""

        if not verify_password(current_password, user.password_hash):
            raise AuthenticationError("Current password is incorrect.")

        if current_password == new_password:
            raise AuthenticationError("New password must be different.")

        user.password_hash = hash_password(new_password)
        self.refresh_tokens.revoke_all_for_user(user.id)
        self.session.commit()