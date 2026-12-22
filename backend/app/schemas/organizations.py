import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.auth import Email, Name

Role = Literal["admin", "member"]


class OrganizationResponse(BaseModel):
    id: uuid.UUID
    name: str
    your_role: Role


class MemberResponse(BaseModel):
    user_id: uuid.UUID
    full_name: str
    email: str
    role: Role


class RoleChange(BaseModel):
    role: Role


class InvitationRequest(BaseModel):
    email: Email
    role: Role = "member"


class InvitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    role: Role
    expires_at: datetime


class NewInvitationResponse(InvitationResponse):
    token: str  # shown once, and never stored


class InvitationToken(BaseModel):
    token: str = Field(max_length=100)


class InvitationPreview(BaseModel):
    organization_name: str
    email: str
    role: Role


class JoinRequest(InvitationToken):
    full_name: Name
    password: str = Field(min_length=12, max_length=128)
