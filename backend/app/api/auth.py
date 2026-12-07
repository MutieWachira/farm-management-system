import json
from urllib.parse import parse_qs

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    PasswordChangeRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    TotpCodeRequest,
    TotpDisableRequest,
    TotpSetupRequest,
    TotpSetupResponse,
    UserProfileUpdateRequest,
    UserResponse,
)
from app.services.auth_service import (
    AuthenticationError,
    AuthService,
    MfaRequiredError,
    UserAlreadyExistsError,
)

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: RegisterRequest,
    session: Session = Depends(get_db),
) -> User:
    """Register a new AgriCore user."""

    service = AuthService(session)

    try:
        return service.register(data)
    except UserAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.post(
    "/login",
    response_model=LoginResponse,
)
async def login(
    request: Request,
    session: Session = Depends(get_db),
) -> LoginResponse:
    """Authenticate a user."""

    content_type = request.headers.get("content-type", "")
    body = await request.body()

    if "application/x-www-form-urlencoded" in content_type:
        form_data = parse_qs(body.decode(), keep_blank_values=True)
        data = LoginRequest(
            email=form_data.get("username", form_data.get("email", [""]))[0],
            password=form_data.get("password", [""])[0],
        )
    else:
        data = LoginRequest.model_validate(json.loads(body))

    service = AuthService(session)

    try:
        access_token, refresh_token = service.authenticate(
            email=data.email,
            password=data.password,
            totp_code=data.totp_code,
        )
    except MfaRequiredError:
        return LoginResponse(mfa_required=True)
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_me(
    current_user: User = Depends(get_current_user),
) -> User:
    """Return the authenticated user."""
    return current_user


@router.patch(
    "/me",
    response_model=UserResponse,
)
def update_me(
    data: UserProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> User:
    """Update the authenticated user's profile."""
    return AuthService(session).update_profile(current_user, data)


@router.post(
    "/me/password",
    status_code=status.HTTP_204_NO_CONTENT,
)
def change_password(
    data: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> Response:
    """Change the authenticated user's password."""
    try:
        AuthService(session).change_password(
            current_user,
            data.current_password,
            data.new_password,
        )
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/me/totp/setup",
    response_model=TotpSetupResponse,
)
def setup_totp(
    data: TotpSetupRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> TotpSetupResponse:
    """Start authenticator-app setup for the authenticated user."""
    try:
        secret, provisioning_uri = AuthService(session).begin_totp_setup(
            current_user,
            data.current_password,
        )
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return TotpSetupResponse(
        secret=secret,
        provisioning_uri=provisioning_uri,
    )


@router.post(
    "/me/totp/enable",
    status_code=status.HTTP_204_NO_CONTENT,
)
def enable_totp(
    data: TotpCodeRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> Response:
    """Confirm and enable authenticator-app two-factor authentication."""
    try:
        AuthService(session).enable_totp(current_user, data.code)
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/me/totp/disable",
    status_code=status.HTTP_204_NO_CONTENT,
)
def disable_totp(
    data: TotpDisableRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> Response:
    """Disable authenticator-app two-factor authentication."""
    try:
        AuthService(session).disable_totp(
            current_user,
            data.current_password,
            data.code,
        )
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/refresh",
    response_model=TokenResponse,
)
def refresh(
    data: RefreshTokenRequest,
    session: Session = Depends(get_db),
) -> TokenResponse:
    """Rotate a refresh token."""

    service = AuthService(session)

    try:
        access_token, refresh_token = service.refresh(
            data.refresh_token,
        )
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post("/logout")
def logout(
    data: RefreshTokenRequest,
    session: Session = Depends(get_db),
) -> dict[str, str]:
    """Revoke a refresh token."""

    AuthService(session).logout(
        data.refresh_token,
    )

    return {
        "message": "Successfully logged out.",
    }