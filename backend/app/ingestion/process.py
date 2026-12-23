"""Turns an uploaded file into passages in the database. Runs after the upload was answered.

Status: uploaded -> processing -> ready, or failed with a message.
Running it again replaces the old passages, so nothing is ever stored twice.
"""

import logging
import uuid

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session, sessionmaker

from app.core import storage
from app.core.config import settings
from app.ingestion.chunk import split_document
from app.ingestion.extract import UnreadableDocument, extract
from app.models import Document, DocumentChunk
from app.rag import embeddings

log = logging.getLogger(__name__)


def process_document(document_id: uuid.UUID, session_factory: sessionmaker) -> None:
    with session_factory() as db:
        filename = _claim(db, document_id)
        if filename is None:
            return
        try:
            pages = extract(storage.path_of(document_id).read_bytes())
            chunks = split_document(pages, settings.chunk_size, settings.chunk_overlap)
            vectors = embeddings.embed(
                [embeddings.searchable_text(filename, chunk.content) for chunk in chunks]
            )
            rows = [
                DocumentChunk(
                    document_id=document_id,
                    position=chunk.position,
                    page_number=chunk.page_number,
                    content=chunk.content,
                    embedding=vector,
                )
                for chunk, vector in zip(chunks, vectors, strict=True)
            ]
            _finish(db, document_id, "ready", rows=rows)
        except (UnreadableDocument, embeddings.ModelUnavailable) as problem:
            _finish(db, document_id, "failed", str(problem))
        except Exception:
            log.exception("Processing failed for document %s", document_id)
            db.rollback()
            _finish(db, document_id, "failed", "Something went wrong. Please try again.")


def _claim(db: Session, document_id: uuid.UUID) -> str | None:
    """Only one run can change "uploaded" to "processing", so work is never done twice.

    Returns the file name, or None if there is nothing to do."""
    filename = db.scalar(
        update(Document)
        .where(Document.id == document_id, Document.status == "uploaded")
        .values(status="processing", error_message=None)
        .returning(Document.filename)
    )
    db.commit()
    return filename


def _finish(
    db: Session,
    document_id: uuid.UUID,
    status: str,
    message: str | None = None,
    rows: list[DocumentChunk] | None = None,
) -> None:
    document = db.scalar(select(Document).where(Document.id == document_id).with_for_update())
    if document is None:  # someone deleted it in the meantime
        db.rollback()
        return
    db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document_id))
    db.add_all(rows or [])
    document.status = status
    document.error_message = message
    document.index_version = settings.index_version if rows else None
    db.commit()


def mark_interrupted(db: Session) -> None:
    """When the program starts, nothing can be running. Such documents were interrupted."""
    db.execute(
        update(Document)
        .where(Document.status.in_(["uploaded", "processing"]))
        .values(status="failed", error_message="Processing was interrupted. Please try again.")
    )
    db.commit()
