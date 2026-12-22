from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 3},
)
SessionLocal = sessionmaker(bind=engine)


def get_db() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session


def get_session_factory() -> sessionmaker:
    """For work that continues after the reply was sent, and needs its own session."""
    return SessionLocal


SessionFactory = Annotated[sessionmaker, Depends(get_session_factory)]
Database = Annotated[Session, Depends(get_db)]
