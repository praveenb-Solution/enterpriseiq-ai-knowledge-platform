"""Rules for creating accounts and checking sign-ins."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Membership, Organization, User
from app.schemas.auth import MembershipInfo, RegisterRequest
from app.security.passwords import hash_password, password_matches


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
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AlreadyExists from None
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.email == email.strip().lower()))
    correct = password_matches(password, user.password_hash if user else None)
    return user if user and correct and user.is_active else None


def list_memberships(db: Session, user: User) -> list[MembershipInfo]:
    rows = db.execute(
        select(Organization.id, Organization.name, Membership.role)
        .join(Membership, Membership.organization_id == Organization.id)
        .where(Membership.user_id == user.id)
        .order_by(Organization.name)
    )
    return [MembershipInfo(organization_id=i, organization_name=n, role=r) for i, n, r in rows]
