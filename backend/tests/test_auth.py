from unittest.mock import Mock
from uuid import uuid4

import jwt
import pyotp
import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user
from app.core.config import Settings
from app.core.security import (
    create_access_token,
    decrypt_totp_secret,
    encrypt_totp_secret,
    hash_password,
    verify_password,
)
from app.db.session import get_db
from app.main import app
from app.models.user import User
from app.schemas.auth import UserProfileUpdateRequest
from app.services.auth_service import (
    AuthenticationError,
    AuthService,
    MfaRequiredError,
)


def test_password_hash_is_not_plaintext() -> None:
    password = "StrongPassword123!"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)


def test_wrong_password_fails() -> None:
    password = "StrongPassword123!"

    hashed = hash_password(password)

    assert not verify_password(
        "WrongPassword123!",
        hashed,
    )


def test_access_token_is_created() -> None:
    token = create_access_token(
        "00000000-0000-0000-0000-000000000001"
    )

    assert isinstance(token, str)
    assert len(token) > 0


def test_access_token_expires_after_one_day(monkeypatch) -> None:
    monkeypatch.delenv("ACCESS_TOKEN_EXPIRE_MINUTES", raising=False)
    settings = Settings(
        database_url="sqlite://",
        jwt_secret_key="a" * 32,
        _env_file=None,
    )
    monkeypatch.setattr(
        "app.core.security.get_settings",
        lambda: settings,
    )

    token = create_access_token(
        "00000000-0000-0000-0000-000000000001"
    )
    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )

    assert settings.access_token_expire_minutes == 1440
    assert payload["exp"] - payload["iat"] == 24 * 60 * 60


def test_profile_update_trims_names_and_persists() -> None:
    session = Mock()
    service = AuthService(session)
    user = User(
        id=uuid4(),
        email="farmer@example.com",
        password_hash=hash_password("OldPassword123!"),
        first_name="Old",
        last_name="Name",
    )

    updated_user = service.update_profile(
        user,
        UserProfileUpdateRequest(
            first_name="  New  ",
            last_name="  Farmer ",
        ),
    )

    assert updated_user.first_name == "New"
    assert updated_user.last_name == "Farmer"
    session.commit.assert_called_once()


def test_password_change_requires_current_password_and_revokes_sessions() -> None:
    session = Mock()
    service = AuthService(session)
    service.refresh_tokens.revoke_all_for_user = Mock()
    user = User(
        id=uuid4(),
        email="farmer@example.com",
        password_hash=hash_password("OldPassword123!"),
        first_name="Farm",
        last_name="Manager",
        is_active=True,
    )

    service.change_password(user, "OldPassword123!", "NewPassword123!")

    assert verify_password("NewPassword123!", user.password_hash)
    service.refresh_tokens.revoke_all_for_user.assert_called_once_with(user.id)
    session.commit.assert_called_once()


def test_password_change_rejects_incorrect_current_password() -> None:
    session = Mock()
    service = AuthService(session)
    service.refresh_tokens.revoke_all_for_user = Mock()
    existing_hash = hash_password("OldPassword123!")
    user = User(
        id=uuid4(),
        email="farmer@example.com",
        password_hash=existing_hash,
        first_name="Farm",
        last_name="Manager",
    )

    with pytest.raises(AuthenticationError):
        service.change_password(user, "WrongPassword123!", "NewPassword123!")

    assert user.password_hash == existing_hash
    service.refresh_tokens.revoke_all_for_user.assert_not_called()
    session.commit.assert_not_called()


def test_totp_secrets_are_encrypted_at_rest() -> None:
    secret = pyotp.random_base32()

    encrypted_secret = encrypt_totp_secret(secret)

    assert encrypted_secret != secret
    assert decrypt_totp_secret(encrypted_secret) == secret


def test_login_requires_and_verifies_totp_code() -> None:
    session = Mock()
    service = AuthService(session)
    secret = pyotp.random_base32()
    user = User(
        id=uuid4(),
        email="farmer@example.com",
        password_hash=hash_password("StrongPassword123!"),
        first_name="Farm",
        last_name="Manager",
        is_active=True,
        totp_enabled=True,
        totp_secret_encrypted=encrypt_totp_secret(secret),
    )
    service.users.get_by_email = Mock(return_value=user)
    service.refresh_tokens.create = Mock()

    with pytest.raises(MfaRequiredError):
        service.authenticate(user.email, "StrongPassword123!")

    with pytest.raises(AuthenticationError):
        service.authenticate(user.email, "StrongPassword123!", "000000")

    access_token, refresh_token = service.authenticate(
        user.email,
        "StrongPassword123!",
        pyotp.TOTP(secret).now(),
    )

    assert access_token
    assert refresh_token
    assert service.refresh_tokens.create.call_count == 1


def test_login_endpoint_returns_mfa_challenge_without_tokens(monkeypatch) -> None:
    user = User(
        id=uuid4(),
        email="farmer@example.com",
        password_hash=hash_password("StrongPassword123!"),
        first_name="Farm",
        last_name="Manager",
        is_active=True,
        totp_enabled=True,
        totp_secret_encrypted=encrypt_totp_secret(pyotp.random_base32()),
    )
    session = Mock()
    session.scalar.return_value = user

    def override_get_db():
        yield session

    monkeypatch.setitem(app.dependency_overrides, get_db, override_get_db)
    client = TestClient(app)
    response = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPassword123!"},
    )

    assert response.status_code == 200
    assert response.json()["mfa_required"] is True
    assert response.json()["access_token"] is None
    assert response.json()["refresh_token"] is None


def test_totp_setup_enable_and_disable_require_valid_codes() -> None:
    session = Mock()
    service = AuthService(session)
    service.refresh_tokens.revoke_all_for_user = Mock()
    user = User(
        id=uuid4(),
        email="farmer@example.com",
        password_hash=hash_password("StrongPassword123!"),
        first_name="Farm",
        last_name="Manager",
        is_active=True,
        totp_enabled=False,
    )

    secret, provisioning_uri = service.begin_totp_setup(
        user,
        "StrongPassword123!",
    )
    pending_secret = user.totp_pending_secret_encrypted
    assert pending_secret is not None
    assert decrypt_totp_secret(pending_secret) == secret
    assert provisioning_uri.startswith("otpauth://totp/")

    with pytest.raises(AuthenticationError):
        service.enable_totp(user, "000000" if pyotp.TOTP(secret).now() != "000000" else "654321")

    service.enable_totp(user, pyotp.TOTP(secret).now())
    assert user.totp_enabled is True
    assert user.totp_secret_encrypted == pending_secret
    assert user.totp_pending_secret_encrypted is None
    service.refresh_tokens.revoke_all_for_user.assert_called_once_with(user.id)

    with pytest.raises(AuthenticationError):
        service.disable_totp(user, "WrongPassword123!", pyotp.TOTP(secret).now())

    service.disable_totp(
        user,
        "StrongPassword123!",
        pyotp.TOTP(secret).now(),
    )
    assert user.totp_enabled is False
    assert user.totp_secret_encrypted is None
    assert service.refresh_tokens.revoke_all_for_user.call_count == 2


def test_authenticated_user_can_update_profile_endpoint(monkeypatch) -> None:
    user = User(
        id=uuid4(),
        email="farmer@example.com",
        password_hash=hash_password("OldPassword123!"),
        first_name="Farm",
        last_name="Manager",
        is_active=True,
    )
    session = Mock()

    def override_get_db():
        yield session

    monkeypatch.setitem(app.dependency_overrides, get_current_user, lambda: user)
    monkeypatch.setitem(app.dependency_overrides, get_db, override_get_db)

    client = TestClient(app)
    response = client.patch(
        "/api/v1/auth/me",
        json={"first_name": "New", "last_name": "Name"},
    )
    password_response = client.post(
        "/api/v1/auth/me/password",
        json={
            "current_password": "OldPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["first_name"] == "New"
    assert response.json()["last_name"] == "Name"
    assert password_response.status_code == 204
    assert verify_password("NewPassword123!", user.password_hash)
    session.execute.assert_called_once()


def test_account_settings_endpoints_require_authentication() -> None:
    client = TestClient(app)

    profile_response = client.patch(
        "/api/v1/auth/me",
        json={"first_name": "New", "last_name": "Name"},
    )
    password_response = client.post(
        "/api/v1/auth/me/password",
        json={
            "current_password": "OldPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert profile_response.status_code == 401
    assert password_response.status_code == 401