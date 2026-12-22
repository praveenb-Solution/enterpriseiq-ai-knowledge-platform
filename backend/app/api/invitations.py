"""For the person who received an invitation link. The secret is sent in the request
body, never in the address, because addresses are often saved in logs."""

from fastapi import APIRouter

from app.core.database import Database
from app.schemas.organizations import InvitationPreview, InvitationToken, JoinRequest
from app.security.current_user import CurrentUser
from app.services import invitations

router = APIRouter(prefix="/invitations", tags=["invitations"])


@router.post("/preview")
def preview(data: InvitationToken, db: Database) -> InvitationPreview:
    invitation, organization = invitations.find(db, data.token)
    return InvitationPreview(
        organization_name=organization.name, email=invitation.email, role=invitation.role
    )


@router.post("/accept", status_code=204)
def accept(data: InvitationToken, user: CurrentUser, db: Database):
    invitations.accept(db, data.token, user)


@router.post("/register", status_code=204)
def accept_with_new_account(data: JoinRequest, db: Database):
    invitations.accept_with_new_account(db, data.token, data.full_name, data.password)
