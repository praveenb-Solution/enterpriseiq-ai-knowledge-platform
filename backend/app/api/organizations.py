from fastapi import APIRouter
from sqlalchemy import select

from app.core.database import Database
from app.models import Membership, Organization, User
from app.schemas.organizations import MemberResponse, OrganizationResponse
from app.security.roles import OrganizationAdmin, OrganizationMember

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get("/{organization_id}")
def get_organization(membership: OrganizationMember, db: Database) -> OrganizationResponse:
    organization = db.get(Organization, membership.organization_id)
    return OrganizationResponse(
        id=organization.id, name=organization.name, your_role=membership.role
    )


@router.get("/{organization_id}/members")
def list_members(membership: OrganizationAdmin, db: Database) -> list[MemberResponse]:
    rows = db.execute(
        select(User.id, User.full_name, User.email, Membership.role)
        .join(Membership, Membership.user_id == User.id)
        .where(Membership.organization_id == membership.organization_id)
        .order_by(User.full_name)
    )
    return [MemberResponse(user_id=i, full_name=n, email=e, role=r) for i, n, e, r in rows]
