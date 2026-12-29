from fastapi import APIRouter, Depends

from app.core.database import Database
from app.rag.llm import ChatModel
from app.schemas.answers import AnswerResponse, AskRequest
from app.security.limits import count_question
from app.security.roles import OrganizationMember
from app.services.answers import answer_question

router = APIRouter(prefix="/organizations/{organization_id}/ask", tags=["answers"])


@router.post("", dependencies=[Depends(count_question)])
def ask(
    data: AskRequest, membership: OrganizationMember, db: Database, model: ChatModel
) -> AnswerResponse:
    """Answers one question without saving it."""
    result = answer_question(db, membership, data.question, model)
    return AnswerResponse(
        answered=result.answer.text is not None,
        answer=result.text,
        sources=result.answer.sources,
        model=model.name,
        search_seconds=result.search_seconds,
        answer_seconds=result.answer_seconds,
    )
