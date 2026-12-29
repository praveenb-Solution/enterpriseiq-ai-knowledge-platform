"""Admins can read the audit log. No endpoint changes or deletes a record."""

from typing import Annotated

from fastapi import APIRouter, Query

from app.core.database import Database
from app.schemas.audit import AuditEntry, AuditPage
from app.security.roles import OrganizationAdmin
from app.services import audit

router = APIRouter(prefix="/organizations/{organization_id}/audit-log", tags=["audit log"])


@router.get("")
def read_audit_log(
    admin: OrganizationAdmin, db: Database, page: Annotated[int, Query(ge=1, le=10_000)] = 1
) -> AuditPage:
    rows = audit.list_page(db, admin.organization_id, page)
    entries = [
        AuditEntry(
            id=entry.id,
            created_at=entry.created_at,
            person=name,
            action=entry.action,
            details=entry.details,
        )
        for entry, name in rows[: audit.PAGE]
    ]
    return AuditPage(entries=entries, has_more=len(rows) > audit.PAGE)
