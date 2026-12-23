from fastapi import APIRouter

from app.core.database import Database
from app.core.errors import Problem
from app.rag import search
from app.rag.embeddings import ModelUnavailable
from app.schemas.search import PassageResponse, SearchRequest
from app.security.roles import OrganizationMember

router = APIRouter(prefix="/organizations/{organization_id}/search", tags=["search"])


# POST, because an address is often saved in logs and a question can be private.
@router.post("")
def find_passages(
    data: SearchRequest, membership: OrganizationMember, db: Database
) -> list[PassageResponse]:
    try:
        return search.search(db, membership, data.question, data.limit)
    except ModelUnavailable as problem:
        raise Problem(503, str(problem)) from None
