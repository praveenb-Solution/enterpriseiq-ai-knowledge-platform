"""The one rule that decides who may read a document. Listing, opening, downloading and,
later, searching all use it."""

import uuid
from typing import Annotated

from fastapi import Depends
from sqlalchemy import ColumnElement, and_, or_, select

from app.core.database import Database
from app.core.errors import Problem
from app.models import Document, DocumentPermission, Membership
from app.security.roles import OrganizationAdmin, OrganizationMember


def can_read(membership: Membership) -> ColumnElement[bool]:
    same_organization = Document.organization_id == membership.organization_id
    if membership.role == "admin":
        return same_organization
    shared = select(DocumentPermission.document_id).where(
        DocumentPermission.user_id == membership.user_id
    )
    return and_(
        same_organization, or_(Document.visibility == "organization", Document.id.in_(shared))
    )


def get_readable(document_id: uuid.UUID, membership: OrganizationMember, db: Database) -> Document:
    document = db.scalar(select(Document).where(Document.id == document_id, can_read(membership)))
    if document is None:
        raise Problem(404, "Document not found.")
    return document


def get_managed(admin: OrganizationAdmin, document: Annotated[Document, Depends(get_readable)]):
    return document


ReadableDocument = Annotated[Document, Depends(get_readable)]
ManagedDocument = Annotated[Document, Depends(get_managed)]  # organization admins only
