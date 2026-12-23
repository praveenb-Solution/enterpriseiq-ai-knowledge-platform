import uuid

from pydantic import BaseModel, ConfigDict

from app.schemas.search import Question


class AskRequest(BaseModel):
    question: Question


class SourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    document_id: uuid.UUID
    filename: str
    page_number: int | None
    content: str


class AnswerResponse(BaseModel):
    answered: bool
    answer: str  # [1] points to the first source
    sources: list[SourceResponse]
    model: str
    search_seconds: float
    answer_seconds: float
