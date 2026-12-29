from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Cookie, Depends, HTTPException, Request, Response
from fastapi.security import OAuth2PasswordRequestForm

from app.core.config import settings
from app.core.database import Database, SessionFactory
from app.models import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    ProfileResponse,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
)
from app.security.current_user import CurrentUser
from app.security.tokens import create_access_token
from app.services import accounts, limits, password_resets, sessions

router = APIRouter(prefix="/auth", tags=["sign-in"])

COOKIE_NAME = "eiq_refresh"
COOKIE_PATH = "/api/v1/auth"
RefreshCookie = Annotated[str | None, Cookie(alias=COOKIE_NAME, include_in_schema=False)]


def get_client_address(request: Request) -> str:
    return request.client.host if request.client else "unknown"


ClientAddress = Annotated[str, Depends(get_client_address)]


def set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        COOKIE_NAME,
        token,
        max_age=settings.refresh_token_days * 24 * 3600,
        path=COOKIE_PATH,
        httponly=True,  # JavaScript cannot read it
        secure=settings.cookie_secure,  # sent only over https when true
        samesite="strict",  # other websites cannot use it
    )


def profile(db: Database, user: User) -> ProfileResponse:
    return ProfileResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_super_admin=user.is_super_admin,
        memberships=accounts.list_memberships(db, user),
    )


@router.post("/register", status_code=201)
def register(data: RegisterRequest, db: Database, address: ClientAddress) -> ProfileResponse:
    limits.count(db, (limits.REGISTER, address))
    try:
        user = accounts.register(db, data)
    except accounts.AlreadyExists:
        raise HTTPException(409, "That email or organization name is already in use.") from None
    return profile(db, user)


@router.post("/login")
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Database,
    response: Response,
    address: ClientAddress,
) -> TokenResponse:
    """Put the email address in the "username" field."""
    user = accounts.sign_in(db, form.username, form.password, address)
    set_refresh_cookie(response, sessions.start(db, user))
    return TokenResponse(access_token=create_access_token(user.id))


@router.post("/refresh")
def refresh(db: Database, response: Response, token: RefreshCookie = None) -> TokenResponse:
    """Get a new access token without typing the password again."""
    result = sessions.refresh(db, token) if token else None
    if result is None:
        raise HTTPException(401, "Please sign in.")
    user, new_token = result
    set_refresh_cookie(response, new_token)
    return TokenResponse(access_token=create_access_token(user.id))


@router.post("/logout", status_code=204)
def logout(db: Database, response: Response, token: RefreshCookie = None) -> None:
    if token:
        sessions.end(db, token)
    response.delete_cookie(COOKIE_NAME, path=COOKIE_PATH)


@router.post("/forgot-password", status_code=202)
def forgot_password(
    data: ForgotPasswordRequest,
    db: Database,
    background: BackgroundTasks,
    session_factory: SessionFactory,
    address: ClientAddress,
) -> None:
    """Always gives the same reply, just as fast, so nobody learns who has an account."""
    limits.count(db, (limits.FORGOT_PASSWORD, address))
    background.add_task(password_resets.send_link, session_factory, data.email)


@router.post("/reset-password", status_code=204)
def reset_password(
    data: ResetPasswordRequest,
    db: Database,
    background: BackgroundTasks,
    response: Response,
    address: ClientAddress,
) -> None:
    email = password_resets.use_link(db, data.token, data.password, address)
    background.add_task(password_resets.confirm, email)
    response.delete_cookie(COOKIE_NAME, path=COOKIE_PATH)


@router.get("/me")
def me(user: CurrentUser, db: Database) -> ProfileResponse:
    return profile(db, user)
