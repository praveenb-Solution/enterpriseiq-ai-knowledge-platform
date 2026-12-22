"""Keeps uploaded files in a private folder. A file is named by its document id, never by
the name the person gave it, so a strange name cannot reach another folder."""

import uuid
from pathlib import Path

from app.core.config import settings


def path_of(document_id: uuid.UUID) -> Path:
    return settings.storage_folder / str(document_id)


def save(document_id: uuid.UUID, data: bytes) -> None:
    settings.storage_folder.mkdir(parents=True, exist_ok=True)
    path_of(document_id).write_bytes(data)


def remove(document_id: uuid.UUID) -> None:
    path_of(document_id).unlink(missing_ok=True)
