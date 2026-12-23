from contextlib import nullcontext

import pytest
from sqlalchemy import select, update

from app.core.config import settings
from app.models import Document, DocumentChunk
from app.rag import embeddings
from scripts.reindex import reindex
from tests.helpers import pretend_embed, register, sign_in


@pytest.fixture
def upload(client):
    organization = register(client, "helen", "Bluebird Supply")["memberships"][0]
    base = f"/api/v1/organizations/{organization['organization_id']}/documents"
    headers = sign_in(client, "helen")

    def send(name, text):
        reply = client.post(base, files={"file": (name, text.encode())}, headers=headers)
        assert reply.status_code == 201
        return client.get(f"{base}/{reply.json()['id']}", headers=headers).json()

    return send


def test_each_passage_is_saved_with_its_own_vector(db, upload):
    text = " ".join(f"Rule number {n} is about topic {n}." for n in range(100))
    assert upload("rules.txt", text)["passages"] > 1
    assert db.scalar(select(Document.index_version)) == settings.index_version
    for chunk in db.scalars(select(DocumentChunk)):
        text = f"Rules\n{chunk.content}"  # the title is part of the vector
        assert list(chunk.embedding) == pytest.approx(pretend_embed([text])[0], abs=1e-6)


def test_missing_model_gives_a_clear_message(upload, monkeypatch):
    def unavailable(texts):
        raise embeddings.ModelUnavailable("The search model is not installed.")

    monkeypatch.setattr(embeddings, "embed", unavailable)
    document = upload("hours.txt", "The office closes at 6 pm.")
    assert document["status"] == "failed"
    assert document["error_message"] == "The search model is not installed."


def test_model_is_never_downloaded_while_running(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "models_folder", tmp_path)
    embeddings._load_model.cache_clear()
    with pytest.raises(embeddings.ModelUnavailable):
        embeddings.embed(["Hello"])
    assert embeddings.embed([]) == []


def test_reindex_updates_only_outdated_documents(db, upload):
    upload("old.txt", "This one used another model.")
    upload("new.txt", "This one is up to date.")
    db.execute(
        update(Document).where(Document.filename == "old.txt").values(index_version="another")
    )
    assert reindex(lambda: nullcontext(db)) == [("old.txt", "ready")]
    assert reindex(lambda: nullcontext(db)) == []


@pytest.mark.parametrize("name", ["travel-policy.pdf", "travel_policy.pdf"])
def test_title_comes_from_the_file_name(name):
    assert embeddings.searchable_text(name, "Text") == "Travel policy\nText"


def test_changing_the_passage_size_changes_the_version(monkeypatch):
    before = settings.index_version
    monkeypatch.setattr(settings, "chunk_size", 400)
    assert settings.index_version != before
