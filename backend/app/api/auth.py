from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from app.core.database import Database
from app.models import User
from app.schemas.auth import ProfileResponse, RegisterRequest, TokenResponse
from app.security.current_user import CurrentUser
from app.security.tokens import create_access_token
from app.services import accounts

router = APIRouter(prefix="/auth", tags=["sign-in"])


def profile(db: Database, user: User) -> ProfileResponse:
    return ProfileResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_super_admin=user.is_super_admin,
        memberships=accounts.list_memberships(db, user),
    )


@router.post("/register", status_code=201)
def register(data: RegisterRequest, db: Database) -> ProfileResponse:
    try:
        user = accounts.register(db, data)
    except accounts.AlreadyExists:
        raise HTTPException(409, "That email or organization name is already in use.") from None
    return profile(db, user)


@router.post("/login")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: Database) -> TokenResponse:
    """Put the email address in the "username" field."""
    user = accounts.authenticate(db, form.username, form.password)
    if user is None:
        raise HTTPException(401, "Wrong email or password.")
    return TokenResponse(access_token=create_access_token(user.id))


@router.get("/me")
def me(user: CurrentUser, db: Database) -> ProfileResponse:
    return profile(db, user)
