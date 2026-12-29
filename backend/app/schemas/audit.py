import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AuditEntry(BaseModel):
    id: uuid.UUID
    created_at: datetime
    person: str | None
    action: str
    details: dict[str, Any]


class AuditPage(BaseModel):
    entries: list[AuditEntry]
    has_more: bool
