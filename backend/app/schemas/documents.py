import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

Visibility = Literal["organization", "restricted"]
Status = Literal["uploaded", "processing", "ready", "failed"]


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    filename: str
    content_type: str
    size_bytes: int
    status: Status
    error_message: str | None
    visibility: Visibility
    created_at: datetime


class DocumentDetails(DocumentResponse):
    passages: int
    reader_ids: list[uuid.UUID] | None  # who it is shared with; shown only to admins


class AccessChange(BaseModel):
    visibility: Visibility
    reader_ids: list[uuid.UUID] = []
