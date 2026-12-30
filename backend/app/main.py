import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.exc import SQLAlchemyError

from app.api import (
    analytics,
    answers,
    audit,
    auth,
    conversations,
    documents,
    health,
    invitations,
    organizations,
    search,
)
from app.core.database import SessionLocal
from app.core.errors import Problem, show_problem
from app.ingestion.process import mark_interrupted

log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        with SessionLocal() as db:
            mark_interrupted(db)
    except SQLAlchemyError:
        log.exception("The database was not available at startup")
    yield


app = FastAPI(
    title="EnterpriseIQ",
    version="0.1.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)
app.add_exception_handler(Problem, show_problem)

for module in (
    health,
    auth,
    organizations,
    documents,
    search,
    answers,
    conversations,
    invitations,
    audit,
    analytics,
):
    app.include_router(module.router, prefix="/api/v1")
