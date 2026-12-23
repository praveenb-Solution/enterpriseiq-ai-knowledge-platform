"""Processes every document whose vectors were made with older settings.

Run it from the backend folder after changing the model or passage size: python -m scripts.reindex
"""

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.database import SessionLocal
from app.ingestion.process import process_document
from app.models import Document
from app.services.documents import request_processing


def reindex(session_factory: sessionmaker) -> list[tuple[str, str]]:
    """Returns the name and new status of each document."""
    results = []
    with session_factory() as db:
        outdated = db.scalars(
            select(Document).where(
                Document.status.in_(["ready", "failed"]),
                Document.index_version.is_distinct_from(settings.index_version),
            )
        ).all()
        for document in outdated:
            request_processing(db, document)
            process_document(document.id, session_factory)
            db.refresh(document)
            results.append((document.filename, document.status))
    return results


if __name__ == "__main__":
    finished = reindex(SessionLocal)
    for filename, status in finished:
        print(f"{status}: {filename}")
    print(f"{len(finished)} documents processed")
