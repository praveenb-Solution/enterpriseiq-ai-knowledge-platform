from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import Database

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    """Is the program running?"""
    return {"status": "ok", "service": "EnterpriseIQ"}


@router.get("/health/ready")
def ready(db: Database) -> dict[str, str]:
    """Can the program do its work? It needs the database."""
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(503, "The database is not available.") from None
    return {"status": "ready", "database": "ok"}
