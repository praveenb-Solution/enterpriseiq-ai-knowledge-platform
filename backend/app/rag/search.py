"""Finds the passages whose meaning is closest to a question.

The permission rule is part of the database query. A passage the person may not read is never
loaded, so it cannot reach the reply or, later, the AI model.
"""

import uuid
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import Document, DocumentChunk, Membership
from app.rag import embeddings
from app.security.documents import can_read


@dataclass
class FoundPassage:
    document_id: uuid.UUID
    filename: str
    page_number: int | None
    content: str
    score: float  # 1 means the same meaning, and about 0 means unrelated


def search(db: Session, membership: Membership, question: str, limit: int) -> list[FoundPassage]:
    vector = embeddings.embed([question])[0]
    distance = DocumentChunk.embedding.cosine_distance(vector)
    rows = db.execute(
        select(
            Document.id,
            Document.filename,
            DocumentChunk.page_number,
            DocumentChunk.content,
            (1 - distance).label("score"),
        )
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(
            can_read(membership),
            Document.status == "ready",
            Document.embedding_model == settings.embedding_model,
        )
        .order_by(distance, DocumentChunk.id)
        .limit(limit)
    )
    return [FoundPassage(*row) for row in rows]
