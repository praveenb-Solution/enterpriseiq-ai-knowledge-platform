"""Rules for inviting people. The invitation link holds a secret that works once."""

import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import Problem
from app.models import Invitation, Membership, Organization, User
from app.security.passwords import hash_password
from app.services import audit

VALID_FOR = timedelta(days=7)


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create(db: Session, admin: Membership, email: str, role: str) -> tuple[Invitation, str]:
    """Return the invitation and its secret. Inviting someone again replaces the old link."""
    organization_id = admin.organization_id
    already_member = db.scalar(
        select(Membership)
        .join(User, User.id == Membership.user_id)
        .where(Membership.organization_id == organization_id, User.email == email)
    )
    if already_member:
        raise Problem(409, "That person is already in this organization.")
    db.execute(
        delete(Invitation).where(
            Invitation.organization_id == organization_id, Invitation.email == email
        )
    )
    token = secrets.token_urlsafe(32)
    invitation = Invitation(
        organization_id=organization_id,
        email=email,
        role=role,
        token_hash=_hash(token),
        expires_at=datetime.now(UTC) + VALID_FOR,
    )
    db.add(invitation)
    audit.record(db, "invitation_created", admin.user_id, organization_id, email=email, role=role)
    db.commit()
    return invitation, token


def find(db: Session, token: str) -> tuple[Invitation, Organization]:
    invitation = db.scalar(
        select(Invitation).where(Invitation.token_hash == _hash(token)).with_for_update()
    )
    if invitation is None or invitation.expires_at < datetime.now(UTC):
        raise Problem(404, "This invitation is no longer valid. Ask for a new one.")
    return invitation, db.get(Organization, invitation.organization_id)


def _join(db: Session, invitation: Invitation, user: User) -> None:
    db.add(
        Membership(
            organization_id=invitation.organization_id, user_id=user.id, role=invitation.role
        )
    )
    audit.record(db, "member_joined", user.id, invitation.organization_id, role=invitation.role)
    db.delete(invitation)
    db.commit()


def accept(db: Session, token: str, user: User) -> None:
    """For someone who already has an account."""
    invitation, _ = find(db, token)
    if invitation.email != user.email:
        raise Problem(403, f"This invitation is for {invitation.email}. Sign in with that email.")
    _join(db, invitation, user)


def accept_with_new_account(db: Session, token: str, full_name: str, password: str) -> None:
    """For someone new. The email comes from the invitation, so it cannot be changed."""
    invitation, _ = find(db, token)
    user = User(email=invitation.email, full_name=full_name, password_hash=hash_password(password))
    try:
        db.add(user)
        db.flush()
    except IntegrityError:
        db.rollback()
        raise Problem(409, "You already have an account. Sign in to accept.") from None
    _join(db, invitation, user)


def cancel(db: Session, admin: Membership, invitation_id: uuid.UUID) -> None:
    invitation = db.get(Invitation, invitation_id)
    if invitation is None or invitation.organization_id != admin.organization_id:
        raise Problem(404, "Invitation not found.")
    audit.record(
        db,
        "invitation_cancelled",
        admin.user_id,
        admin.organization_id,
        email=invitation.email,
    )
    db.delete(invitation)
    db.commit()
