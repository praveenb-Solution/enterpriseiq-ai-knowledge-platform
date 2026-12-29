"""Keeps a record of important actions: who did what, and when.

A record is saved together with the action itself, so there is never one without the other.
Questions are private and are not recorded. Never put a password or a link in the details.
"""

import uuid
from datetime import UTC, datetime

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.models import AuditLog, Membership, User

PAGE = 50
# These belong to a person, not to one organization. Admins see those of their own members.
ACCOUNT_ACTIONS = ["signed_in", "sign_in_failed", "password_changed"]


def record(
    db: Session,
    action: str,
    user_id: uuid.UUID | None,
    organization_id: uuid.UUID | None = None,
    **details: object,
) -> None:
    db.add(
        AuditLog(
            action=action,
            user_id=user_id,
            organization_id=organization_id,
            details=details,
            created_at=datetime.now(UTC),
        )
    )


def list_page(
    db: Session, organization_id: uuid.UUID, page: int
) -> list[tuple[AuditLog, str | None]]:
    """The newest records first, with names. One extra row shows that there is another page."""
    members = select(Membership.user_id).where(Membership.organization_id == organization_id)
    visible = or_(
        AuditLog.organization_id == organization_id,
        and_(AuditLog.action.in_(ACCOUNT_ACTIONS), AuditLog.user_id.in_(members)),
    )
    rows = db.execute(
        select(AuditLog, User.full_name)
        .join(User, User.id == AuditLog.user_id, isouter=True)
        .where(visible)
        .order_by(AuditLog.created_at.desc(), AuditLog.id)
        .offset((page - 1) * PAGE)
        .limit(PAGE + 1)
    )
    return [(entry, name) for entry, name in rows]
