import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class ConversationSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    created_at: datetime


class MessageSourceResponse(BaseModel):
    number: int  # the [1] in the text; a number without a source is no longer available
    document_id: uuid.UUID
    filename: str
    page_number: int | None
    content: str


class MessageResponse(BaseModel):
    id: uuid.UUID
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime
    answered: bool | None
    seconds: float | None
    feedback: Literal["good", "bad"] | None
    sources: list[MessageSourceResponse]


class ConversationResponse(ConversationSummary):
    messages: list[MessageResponse]


class FeedbackRequest(BaseModel):
    feedback: Literal["good", "bad"] | None
