import uuid
from datetime import UTC, datetime

from fastapi import APIRouter
from sqlalchemy import select

from app.core.database import Database
from app.models import Invitation, Membership, Organization, User
from app.schemas.organizations import (
    InvitationRequest,
    InvitationResponse,
    MemberResponse,
    NewInvitationResponse,
    OrganizationResponse,
    RoleChange,
)
from app.security.roles import OrganizationAdmin, OrganizationMember
from app.services import invitations, members

router = APIRouter(prefix="/organizations/{organization_id}", tags=["organizations"])


@router.get("")
def get_organization(membership: OrganizationMember, db: Database) -> OrganizationResponse:
    organization = db.get(Organization, membership.organization_id)
    return OrganizationResponse(
        id=organization.id, name=organization.name, your_role=membership.role
    )


@router.get("/members")
def list_members(admin: OrganizationAdmin, db: Database) -> list[MemberResponse]:
    rows = db.execute(
        select(User.id, User.full_name, User.email, Membership.role)
        .join(Membership, Membership.user_id == User.id)
        .where(Membership.organization_id == admin.organization_id)
        .order_by(User.full_name)
    )
    return [MemberResponse(user_id=i, full_name=n, email=e, role=r) for i, n, e, r in rows]


@router.patch("/members/{user_id}", status_code=204)
def change_role(user_id: uuid.UUID, data: RoleChange, admin: OrganizationAdmin, db: Database):
    members.change_role(db, admin.organization_id, user_id, data.role)


@router.delete("/members/{user_id}", status_code=204)
def remove_member(user_id: uuid.UUID, admin: OrganizationAdmin, db: Database):
    members.remove(db, admin.organization_id, user_id)


@router.get("/invitations")
def list_invitations(admin: OrganizationAdmin, db: Database) -> list[InvitationResponse]:
    waiting = select(Invitation).where(
        Invitation.organization_id == admin.organization_id,
        Invitation.expires_at > datetime.now(UTC),
    )
    return db.scalars(waiting.order_by(Invitation.email)).all()


@router.post("/invitations", status_code=201)
def invite(
    data: InvitationRequest, admin: OrganizationAdmin, db: Database
) -> NewInvitationResponse:
    invitation, token = invitations.create(db, admin.organization_id, data.email, data.role)
    details = InvitationResponse.model_validate(invitation).model_dump()
    return NewInvitationResponse(**details, token=token)


@router.delete("/invitations/{invitation_id}", status_code=204)
def cancel_invitation(invitation_id: uuid.UUID, admin: OrganizationAdmin, db: Database):
    invitations.cancel(db, admin.organization_id, invitation_id)
