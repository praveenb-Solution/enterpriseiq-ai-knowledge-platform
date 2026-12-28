"""Rules for the people in one organization."""

import uuid

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.errors import Problem
from app.models import Conversation, Document, DocumentPermission, Membership, Organization


def _get_locked(db: Session, organization_id: uuid.UUID, user_id: uuid.UUID) -> Membership:
    # Locking the organization makes two admins' changes wait for each other,
    # so they cannot remove one another at the same moment and leave no admin.
    db.scalar(select(Organization).where(Organization.id == organization_id).with_for_update())
    membership = db.get(Membership, (organization_id, user_id), populate_existing=True)
    if membership is None:
        raise Problem(404, "That person is not in this organization.")
    return membership


def _keep_one_admin(db: Session, membership: Membership) -> None:
    if membership.role != "admin":
        return
    admins = db.scalar(
        select(func.count())
        .select_from(Membership)
        .where(
            Membership.organization_id == membership.organization_id,
            Membership.role == "admin",
        )
    )
    if admins == 1:
        raise Problem(409, "An organization needs at least one admin.")


def change_role(db: Session, organization_id: uuid.UUID, user_id: uuid.UUID, role: str) -> None:
    membership = _get_locked(db, organization_id, user_id)
    if role != "admin":
        _keep_one_admin(db, membership)
    membership.role = role
    db.commit()


def remove(db: Session, organization_id: uuid.UUID, user_id: uuid.UUID) -> None:
    membership = _get_locked(db, organization_id, user_id)
    _keep_one_admin(db, membership)
    # Otherwise, someone who is invited again later would get their old documents back.
    theirs = select(Document.id).where(Document.organization_id == organization_id)
    db.execute(
        delete(DocumentPermission).where(
            DocumentPermission.user_id == user_id, DocumentPermission.document_id.in_(theirs)
        )
    )
    db.execute(
        delete(Conversation).where(
            Conversation.user_id == user_id, Conversation.organization_id == organization_id
        )
    )
    db.delete(membership)
    db.commit()
