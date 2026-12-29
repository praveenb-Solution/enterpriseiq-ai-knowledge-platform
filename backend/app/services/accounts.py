"""Rules for creating accounts and checking sign-ins."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import Problem
from app.models import Membership, Organization, User
from app.schemas.auth import MembershipInfo, RegisterRequest
from app.security.passwords import hash_password, password_matches
from app.services import audit, limits


class AlreadyExists(Exception):
    """The email or the organization name is taken."""


def register(db: Session, data: RegisterRequest) -> User:
    """Create a person and their new organization. That person becomes its admin."""
    user = User(
        email=data.email,
        full_name=data.full_name,
        password_hash=hash_password(data.password),
    )
    organization = Organization(name=data.organization_name)
    try:
        db.add_all([user, organization])
        db.flush()
        db.add(Membership(organization_id=organization.id, user_id=user.id, role="admin"))
        audit.record(db, "organization_created", user.id, organization.id)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AlreadyExists from None
    return user


def sign_in(db: Session, email: str, password: str, address: str) -> User:
    email = email.strip().lower()
    here = f"{email} {address}"
    # Counted before the password is checked, so many tries at once do not slip through.
    attempts = limits.count(
        db,
        (limits.SIGN_IN, here),
        (limits.SIGN_IN_PERSON, email),
        (limits.SIGN_IN_ADDRESS, address),
    )
    user = db.scalar(select(User).where(User.email == email))
    correct = password_matches(password, user.password_hash if user else None)
    if not (user and correct and user.is_active):
        # Also saved when the email is unknown, so both cases take the same time.
        audit.record(db, "sign_in_failed", user.id if user else None)
        db.commit()
        raise Problem(401, "Wrong email or password.")
    limits.clear(db, limits.SIGN_IN, here)
    limits.undo(db, attempts)
    audit.record(db, "signed_in", user.id)
    db.commit()
    return user


def list_memberships(db: Session, user: User) -> list[MembershipInfo]:
    rows = db.execute(
        select(Organization.id, Organization.name, Membership.role)
        .join(Membership, Membership.organization_id == Organization.id)
        .where(Membership.user_id == user.id)
        .order_by(Organization.name)
    )
    return [MembershipInfo(organization_id=i, organization_name=n, role=r) for i, n, r in rows]
