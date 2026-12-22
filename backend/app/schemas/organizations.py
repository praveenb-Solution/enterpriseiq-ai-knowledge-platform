import uuid

from pydantic import BaseModel


class OrganizationResponse(BaseModel):
    id: uuid.UUID
    name: str
    your_role: str


class MemberResponse(BaseModel):
    user_id: uuid.UUID
    full_name: str
    email: str
    role: str
