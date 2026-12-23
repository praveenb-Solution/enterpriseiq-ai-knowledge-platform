from time import perf_counter

from fastapi import APIRouter

from app.core.config import settings
from app.core.database import Database
from app.core.errors import Problem
from app.rag.answer import write_answer
from app.rag.embeddings import ModelUnavailable
from app.rag.llm import ChatModel, LanguageModelUnavailable
from app.rag.search import search
from app.schemas.answers import AnswerResponse, AskRequest
from app.security.roles import OrganizationMember

router = APIRouter(prefix="/organizations/{organization_id}/ask", tags=["answers"])

NOT_ENOUGH = "There is not enough information in the documents you can read."


@router.post("")
def ask(
    data: AskRequest, membership: OrganizationMember, db: Database, model: ChatModel
) -> AnswerResponse:
    start = perf_counter()
    try:
        passages = search(db, membership, data.question, settings.answer_passages)
        db.commit()  # gives the database connection back while the model is writing
        found = perf_counter()
        answer = write_answer(data.question, passages, model)
    except (ModelUnavailable, LanguageModelUnavailable) as problem:
        raise Problem(503, str(problem)) from None
    return AnswerResponse(
        answered=answer.text is not None,
        answer=answer.text or NOT_ENOUGH,
        sources=answer.sources,
        model=model.name,
        search_seconds=round(found - start, 2),
        answer_seconds=round(perf_counter() - found, 2),
    )
