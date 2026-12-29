"""The shape of the data that goes in and out of the sign-in endpoints."""

import uuid
from typing import Annotated

from pydantic import AfterValidator, BaseModel, EmailStr, Field, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=200)]
Email = Annotated[EmailStr, AfterValidator(str.lower)]
NewPassword = Annotated[str, Field(min_length=12, max_length=128)]


class RegisterRequest(BaseModel):
    full_name: Name
    email: Email
    password: NewPassword
    organization_name: Name


class ForgotPasswordRequest(BaseModel):
    email: Email


class ResetPasswordRequest(BaseModel):
    token: str = Field(max_length=100)
    password: NewPassword


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class MembershipInfo(BaseModel):
    organization_id: uuid.UUID
    organization_name: str
    role: str


class ProfileResponse(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    is_super_admin: bool
    memberships: list[MembershipInfo]
