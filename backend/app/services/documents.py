"""Rules for uploading, sharing and deleting documents."""

import hashlib
import uuid

from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import storage
from app.core.config import settings
from app.core.errors import Problem
from app.ingestion.extract import UnreadableDocument, detect_type
from app.models import Document, DocumentPermission, Membership, User
from app.services import audit


def clean_filename(name: str | None) -> str:
    name = (name or "").replace("\\", "/").split("/")[-1]
    return "".join(c for c in name if c.isprintable()).strip()[-255:] or "document"


def upload(
    db: Session,
    admin: Membership,
    filename: str | None,
    data: bytes,
    visibility: str,
    reader_ids: list[uuid.UUID],
) -> Document:
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise Problem(413, f"The file is larger than {settings.max_upload_mb} MB.")
    try:
        content_type = detect_type(data)
    except UnreadableDocument as problem:
        raise Problem(422, str(problem)) from None
    count = db.scalar(
        select(func.count())
        .select_from(Document)
        .where(Document.organization_id == admin.organization_id)
    )
    if count >= settings.max_documents:
        raise Problem(409, f"The limit of {settings.max_documents} documents is reached.")

    document = Document(
        id=uuid.uuid4(),
        organization_id=admin.organization_id,
        uploaded_by=admin.user_id,
        filename=clean_filename(filename),
        content_type=content_type,
        size_bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(),
    )
    db.add(document)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise Problem(409, "This file was already uploaded.") from None
    readers = _set_access(db, document, visibility, reader_ids)
    _record(db, "document_uploaded", admin.user_id, document, readers=readers)
    storage.save(document.id, data)
    try:
        db.commit()
    except Exception:
        storage.remove(document.id)
        raise
    return document


def change_access(
    db: Session,
    admin: Membership,
    document: Document,
    visibility: str,
    reader_ids: list[uuid.UUID],
) -> None:
    readers = _set_access(db, document, visibility, reader_ids)
    _record(db, "access_changed", admin.user_id, document, readers=readers)
    db.commit()


def _set_access(
    db: Session, document: Document, visibility: str, reader_ids: list[uuid.UUID]
) -> list[str]:
    """Returns the names of the people it is shared with."""
    wanted = set(reader_ids) if visibility == "restricted" else set()
    names = db.scalars(
        select(User.full_name)
        .join(Membership, Membership.user_id == User.id)
        .where(Membership.organization_id == document.organization_id, User.id.in_(wanted))
        .order_by(User.full_name)
    ).all()
    if len(names) != len(wanted):
        raise Problem(422, "You can share only with people in this organization.")
    document.visibility = visibility
    db.execute(delete(DocumentPermission).where(DocumentPermission.document_id == document.id))
    db.add_all(DocumentPermission(document_id=document.id, user_id=user_id) for user_id in wanted)
    return list(names)


def _record(
    db: Session, action: str, user_id: uuid.UUID, document: Document, **details: object
) -> None:
    if "readers" in details:
        details["visibility"] = document.visibility
    audit.record(db, action, user_id, document.organization_id, file=document.filename, **details)


def record_download(db: Session, user_id: uuid.UUID, document: Document) -> None:
    _record(db, "document_downloaded", user_id, document)
    db.commit()


def request_processing(db: Session, document: Document) -> None:
    changed = db.execute(
        update(Document)
        .where(Document.id == document.id, Document.status.in_(["ready", "failed"]))
        .values(status="uploaded", error_message=None)
    ).rowcount
    db.commit()
    if not changed:
        raise Problem(409, "This document is already being processed.")
    db.refresh(document)


def remove(db: Session, user_id: uuid.UUID, document: Document) -> None:
    document_id = document.id
    _record(db, "document_deleted", user_id, document)
    db.delete(document)
    db.commit()
    storage.remove(document_id)
