"""Add one of these to an endpoint whose address contains {organization_id}.

OrganizationMember: anyone who belongs to that organization.
OrganizationAdmin:  only its admins.
"""

import uuid
from typing import Annotated

from fastapi import Depends, HTTPException

from app.core.database import Database
from app.models import Membership
from app.security.current_user import CurrentUser


def get_membership(organization_id: uuid.UUID, user: CurrentUser, db: Database) -> Membership:
    membership = db.get(Membership, (organization_id, user.id))
    if membership is None:
        # Outsiders get the same reply whether or not the organization exists.
        raise HTTPException(404, "Organization not found.")
    return membership


OrganizationMember = Annotated[Membership, Depends(get_membership)]


def get_admin_membership(membership: OrganizationMember) -> Membership:
    if membership.role != "admin":
        raise HTTPException(403, "Only an organization admin can do this.")
    return membership


OrganizationAdmin = Annotated[Membership, Depends(get_admin_membership)]
