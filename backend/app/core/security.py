import base64
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
import pyotp
from cryptography.fernet import Fernet, InvalidToken
from pwdlib import PasswordHash

from app.core.config import get_settings

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Hash a plain text password using Argon2."""
    return password_hash.hash(password)


def verify_password(password: str, password_hash_value) -> bool:
    """Verify a plain text password against its stored hash."""
    return password_hash.verify(password, password_hash_value)

def hash_token(token: str) -> str:
    """Create a SHA-256 fingerprint of a refresh token."""
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

def create_refresh_token_value() -> str:
    """Generate a cryptographically secure refresh token value."""
    return secrets.token_urlsafe(64)

def create_access_token(subject: str) -> str:
    """Create a short lived JWT access token"""
    settings = get_settings()

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(minutes=settings.access_token_expire_minutes)

    payload: dict[str, Any] = {
        "sub": subject,
        "type": "access",
        "iat": now,
        "exp": expires_at,
    }

    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(subject: str) -> str:
    """Create a long lived jwt refresh token"""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=settings.refresh_token_expire_days)
    payload: dict[str, Any] = {
        "sub": subject,
        "type": "refresh",
        "iat": now,
        "exp": expires_at,
    }
    return jwt.encode(
        payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )


def _totp_cipher() -> Fernet:
    settings = get_settings()
    encryption_secret = settings.totp_encryption_key or settings.jwt_secret_key
    derived_key = hashlib.sha256(
        f"agricore:totp:{encryption_secret}".encode()
    ).digest()
    return Fernet(base64.urlsafe_b64encode(derived_key))


def encrypt_totp_secret(secret: str) -> str:
    """Encrypt an authenticator secret before it is stored."""
    return _totp_cipher().encrypt(secret.encode("utf-8")).decode("ascii")


def decrypt_totp_secret(encrypted_secret: str) -> str:
    """Decrypt a stored authenticator secret."""
    try:
        return _totp_cipher().decrypt(encrypted_secret.encode("ascii")).decode("utf-8")
    except (InvalidToken, UnicodeDecodeError) as exc:
        raise RuntimeError("Unable to decrypt the stored authenticator secret.") from exc


def create_totp_secret() -> str:
    """Generate a high-entropy secret compatible with authenticator apps."""
    return pyotp.random_base32()


def create_totp_provisioning_uri(secret: str, email: str) -> str:
    """Create an otpauth URI that Google Authenticator and similar apps support."""
    return pyotp.TOTP(secret).provisioning_uri(
        name=email,
        issuer_name=get_settings().app_name,
    )


def verify_totp_code(secret: str, code: str) -> bool:
    """Verify a six-digit TOTP code with a one-step clock-skew allowance."""
    return pyotp.TOTP(secret).verify(code, valid_window=1)
