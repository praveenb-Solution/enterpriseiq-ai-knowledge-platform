import uuid

import pytest
from sqlalchemy import func, select, update

from app.core.config import settings
from app.ingestion import process
from app.models import Document, DocumentChunk, DocumentPermission, Membership
from tests.helpers import register, sign_in

TEXT = b"The office closes at 6 pm on Fridays."


@pytest.fixture
def bluebird(client, db):
    """Helen is the admin. Victor and Maya are members. Returns the address and their ids."""
    helen = register(client, "helen", "Bluebird Supply")
    organization_id = helen["memberships"][0]["organization_id"]
    ids = {"helen": helen["id"]}
    for name in ("victor", "maya"):
        ids[name] = register(client, name, f"{name}'s company")["id"]
        db.add(
            Membership(
                organization_id=uuid.UUID(organization_id),
                user_id=uuid.UUID(ids[name]),
                role="member",
            )
        )
    db.commit()
    return f"/api/v1/organizations/{organization_id}", ids


@pytest.fixture
def base(bluebird):
    return f"{bluebird[0]}/documents"


@pytest.fixture
def helen(client, bluebird):
    return sign_in(client, "helen")


def upload(client, base, headers, name="hours.txt", data=TEXT, **form):
    return client.post(base, files={"file": (name, data)}, data=form, headers=headers)


def names(client, base, person):
    reply = client.get(base, headers=sign_in(client, person))
    return [document["filename"] for document in reply.json()]


def test_upload_is_processed_into_passages(client, db, base, helen):
    reply = upload(client, base, helen)
    assert reply.status_code == 201
    assert reply.json()["visibility"] == "restricted"
    details = client.get(f"{base}/{reply.json()['id']}", headers=helen).json()
    assert (details["status"], details["passages"]) == ("ready", 1)
    assert db.scalar(select(DocumentChunk.content)) == TEXT.decode()


def test_members_see_only_what_is_shared_with_them(client, bluebird, base, helen):
    ids = bluebird[1]
    upload(client, base, helen, "private.txt", b"Only for admins.")
    upload(client, base, helen, "victor.txt", b"Only for Victor.", reader_ids=[ids["victor"]])
    upload(client, base, helen, "everyone.txt", b"For everyone.", visibility="organization")
    assert sorted(names(client, base, "helen")) == ["everyone.txt", "private.txt", "victor.txt"]
    assert sorted(names(client, base, "victor")) == ["everyone.txt", "victor.txt"]
    assert names(client, base, "maya") == ["everyone.txt"]


def test_hidden_document_cannot_be_opened_or_downloaded(client, base, helen):
    document = f"{base}/{upload(client, base, helen).json()['id']}"
    victor = sign_in(client, "victor")
    for address in (document, f"{document}/file"):
        assert client.get(address, headers=victor).status_code == 404
        assert client.get(address, headers=helen).status_code == 200


def test_member_can_read_but_not_manage(client, base, helen):
    document = upload(client, base, helen, visibility="organization").json()["id"]
    victor = sign_in(client, "victor")
    address = f"{base}/{document}"
    assert client.get(address, headers=victor).json()["reader_ids"] is None
    assert upload(client, base, victor, data=b"Something new").status_code == 403
    assert client.delete(address, headers=victor).status_code == 403
    assert client.post(f"{address}/process", headers=victor).status_code == 403
    body = {"visibility": "organization"}
    assert client.put(f"{address}/access", json=body, headers=victor).status_code == 403


def test_access_can_be_given_and_taken_away(client, bluebird, base, helen):
    ids = bluebird[1]
    address = f"{base}/{upload(client, base, helen).json()['id']}/access"
    for readers in ([ids["victor"]], [ids["maya"]]):
        body = {"visibility": "restricted", "reader_ids": readers}
        assert client.put(address, json=body, headers=helen).status_code == 204
    assert names(client, base, "victor") == []
    assert names(client, base, "maya") == ["hours.txt"]


def test_sharing_with_an_outsider_is_refused(client, db, base, helen):
    nadia = register(client, "nadia", "Harbor Logistics")["id"]
    assert upload(client, base, helen, reader_ids=[nadia]).status_code == 422
    db.rollback()
    assert db.scalar(select(func.count()).select_from(Document)) == 0


def test_removed_member_loses_shared_documents_for_good(client, db, bluebird, base, helen):
    organization, ids = bluebird
    upload(client, base, helen, reader_ids=[ids["victor"]])
    client.delete(f"{organization}/members/{ids['victor']}", headers=helen)
    assert db.scalar(select(func.count()).select_from(DocumentPermission)) == 0


def test_same_file_twice_is_refused(client, base, helen):
    assert upload(client, base, helen).status_code == 201
    assert upload(client, base, helen, name="copy.txt").status_code == 409


def test_wrong_type_and_size_are_refused(client, base, helen, monkeypatch):
    assert upload(client, base, helen, "report.pdf", b"\x89PNG\r\n\x00").status_code == 422
    monkeypatch.setattr(settings, "max_upload_mb", 0)
    assert upload(client, base, helen).status_code == 413


def test_document_limit(client, base, helen, monkeypatch):
    monkeypatch.setattr(settings, "max_documents", 1)
    assert upload(client, base, helen).status_code == 201
    assert upload(client, base, helen, data=b"Another file").status_code == 409


def test_dangerous_file_name_is_cleaned(client, base, helen, tmp_path):
    reply = upload(client, base, helen, name="../../etc/pass\nwd.txt").json()
    assert "/" not in reply["filename"] and "\n" not in reply["filename"]
    assert [path.name for path in tmp_path.iterdir()] == [reply["id"]]


def test_damaged_file_fails_with_a_message(client, base, helen):
    document = upload(client, base, helen, "broken.pdf", b"%PDF-1.7 broken").json()["id"]
    details = client.get(f"{base}/{document}", headers=helen).json()
    assert details["status"] == "failed"
    assert details["error_message"] == "The file is damaged and could not be read."


def test_failure_can_be_tried_again_without_duplicates(client, db, base, helen, monkeypatch):
    def broken(*args):
        raise RuntimeError("secret detail")

    with monkeypatch.context() as patch:
        patch.setattr(process, "split_document", broken)
        address = f"{base}/{upload(client, base, helen).json()['id']}"
        failed = client.get(address, headers=helen).json()
        assert failed["error_message"] == "Something went wrong. Please try again."
    for _ in range(2):
        assert client.post(f"{address}/process", headers=helen).status_code == 202
    details = client.get(address, headers=helen).json()
    assert (details["status"], details["error_message"]) == ("ready", None)
    assert db.scalar(select(func.count()).select_from(DocumentChunk)) == 1


def test_running_document_cannot_be_started_twice(client, db, base, helen):
    address = f"{base}/{upload(client, base, helen).json()['id']}"
    db.execute(update(Document).values(status="processing"))
    assert client.post(f"{address}/process", headers=helen).status_code == 409


def test_interrupted_documents_are_marked_at_startup(client, db, base, helen):
    address = f"{base}/{upload(client, base, helen).json()['id']}"
    db.execute(update(Document).values(status="processing"))
    process.mark_interrupted(db)
    db.expire_all()
    assert client.get(address, headers=helen).json()["status"] == "failed"


def test_delete_removes_the_file_and_its_passages(client, db, base, helen, tmp_path):
    address = f"{base}/{upload(client, base, helen).json()['id']}"
    assert client.delete(address, headers=helen).status_code == 204
    assert client.get(address, headers=helen).status_code == 404
    assert list(tmp_path.iterdir()) == []
    assert db.scalar(select(func.count()).select_from(DocumentChunk)) == 0
