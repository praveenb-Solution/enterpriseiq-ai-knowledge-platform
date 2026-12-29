import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, File, Form, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import func, select

from app.core import storage
from app.core.config import settings
from app.core.database import Database, SessionFactory
from app.core.errors import Problem
from app.ingestion.process import process_document
from app.models import Document, DocumentChunk, DocumentPermission
from app.schemas.documents import AccessChange, DocumentDetails, DocumentResponse, Visibility
from app.security.documents import ManagedDocument, ReadableDocument, can_read
from app.security.roles import OrganizationAdmin, OrganizationMember
from app.services import documents

router = APIRouter(prefix="/organizations/{organization_id}/documents", tags=["documents"])


@router.get("")
def list_documents(membership: OrganizationMember, db: Database) -> list[DocumentResponse]:
    newest_first = select(Document).where(can_read(membership)).order_by(Document.created_at.desc())
    return db.scalars(newest_first).all()


@router.post("", status_code=201)
def upload(
    admin: OrganizationAdmin,
    db: Database,
    session_factory: SessionFactory,
    background: BackgroundTasks,
    file: Annotated[UploadFile, File()],
    visibility: Annotated[Visibility, Form()] = "restricted",
    reader_ids: Annotated[list[uuid.UUID], Form()] = [],  # noqa: B006
) -> DocumentResponse:
    data = file.file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    document = documents.upload(db, admin, file.filename, data, visibility, reader_ids)
    reply = DocumentResponse.model_validate(document)
    background.add_task(process_document, document.id, session_factory)
    return reply


@router.get("/{document_id}")
def get_document(
    document: ReadableDocument, membership: OrganizationMember, db: Database
) -> DocumentDetails:
    passages = db.scalar(
        select(func.count())
        .select_from(DocumentChunk)
        .where(DocumentChunk.document_id == document.id)
    )
    readers = None
    if membership.role == "admin":
        readers = db.scalars(
            select(DocumentPermission.user_id).where(DocumentPermission.document_id == document.id)
        ).all()
    details = DocumentResponse.model_validate(document).model_dump()
    return DocumentDetails(**details, passages=passages, reader_ids=readers)


@router.get("/{document_id}/file")
def download(
    document: ReadableDocument, membership: OrganizationMember, db: Database
) -> FileResponse:
    path = storage.path_of(document.id)
    if not path.exists():
        raise Problem(404, "The file is missing.")
    documents.record_download(db, membership.user_id, document)
    return FileResponse(
        path,
        media_type=document.content_type,
        filename=document.filename,
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.put("/{document_id}/access", status_code=204)
def change_access(
    data: AccessChange, admin: OrganizationAdmin, document: ManagedDocument, db: Database
):
    documents.change_access(db, admin, document, data.visibility, data.reader_ids)


@router.post("/{document_id}/process", status_code=202)
def process_again(
    document: ManagedDocument,
    db: Database,
    session_factory: SessionFactory,
    background: BackgroundTasks,
) -> DocumentResponse:
    documents.request_processing(db, document)
    reply = DocumentResponse.model_validate(document)
    background.add_task(process_document, document.id, session_factory)
    return reply


@router.delete("/{document_id}", status_code=204)
def delete_document(admin: OrganizationAdmin, document: ManagedDocument, db: Database):
    documents.remove(db, admin.user_id, document)
