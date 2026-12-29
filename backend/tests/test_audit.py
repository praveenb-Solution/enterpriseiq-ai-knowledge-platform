import pytest

from app.core import mail
from app.services import audit
from tests.helpers import PASSWORD, register, sign_in, upload


def read(client, bluebird, headers, page=1):
    reply = client.get(f"{bluebird[0]}/audit-log", params={"page": page}, headers=headers)
    assert reply.status_code == 200, reply.text
    return reply.json()


def lines(client, bluebird, headers):
    """The records as short tuples, the oldest first."""
    entries = read(client, bluebird, headers)["entries"]
    return [(e["person"], e["action"], e["details"]) for e in reversed(entries)]


def test_document_actions_are_recorded(client, bluebird, base, helen):
    address, ids = bluebird
    document = f"{base}/{upload(client, base, helen).json()['id']}"
    access = {"visibility": "restricted", "reader_ids": [ids["victor"]]}
    client.put(f"{document}/access", json=access, headers=helen)
    client.get(f"{document}/file", headers=sign_in(client, "victor"))
    client.delete(document, headers=helen)
    file = {"file": "hours.txt"}
    assert [line for line in lines(client, bluebird, helen) if "file" in line[2]] == [
        ("Helen", "document_uploaded", {**file, "visibility": "restricted", "readers": []}),
        ("Helen", "access_changed", {**file, "visibility": "restricted", "readers": ["Victor"]}),
        ("Victor", "document_downloaded", file),
        ("Helen", "document_deleted", file),
    ]


def test_people_actions_are_recorded(client, bluebird, helen):
    address, ids = bluebird
    for email in ("ann@example.com", "bob@example.com"):
        invitation = client.post(f"{address}/invitations", json={"email": email}, headers=helen)
        if email.startswith("ann"):
            body = {"token": invitation.json()["token"], "full_name": "Ann", "password": PASSWORD}
            assert client.post("/api/v1/invitations/register", json=body).is_success
    client.delete(f"{address}/invitations/{invitation.json()['id']}", headers=helen)
    client.patch(f"{address}/members/{ids['victor']}", json={"role": "admin"}, headers=helen)
    client.delete(f"{address}/members/{ids['victor']}", headers=helen)
    assert lines(client, bluebird, helen) == [
        ("Helen", "organization_created", {}),
        ("Helen", "signed_in", {}),
        ("Helen", "invitation_created", {"email": "ann@example.com", "role": "member"}),
        ("Ann", "member_joined", {"role": "member"}),
        ("Helen", "invitation_created", {"email": "bob@example.com", "role": "member"}),
        ("Helen", "invitation_cancelled", {"email": "bob@example.com"}),
        ("Helen", "role_changed", {"person": "Victor", "role": "admin"}),
        ("Helen", "member_removed", {"person": "Victor"}),
    ]


def test_sign_ins_are_shown_only_for_members(client, bluebird, helen):
    register(client, "nadia", "Harbor Logistics")
    sign_in(client, "nadia")
    for name in ("victor", "nadia", "nobody"):
        form = {"username": f"{name}@example.com", "password": "a wrong password"}
        client.post("/api/v1/auth/login", data=form)
    assert lines(client, bluebird, helen)[1:] == [
        ("Helen", "signed_in", {}),
        ("Victor", "sign_in_failed", {}),
    ]


def test_refused_actions_leave_no_record(client, bluebird, helen):
    before = lines(client, bluebird, helen)
    address, ids = bluebird
    assert client.delete(f"{address}/members/{ids['helen']}", headers=helen).status_code == 409
    assert upload(client, f"{address}/documents", helen, data=b"\x89PNG\x00").status_code == 422
    assert lines(client, bluebird, helen) == before


def test_no_secret_or_question_is_recorded(client, bluebird, helen, model, monkeypatch):
    emails = []
    monkeypatch.setattr(mail, "send", lambda to, subject, text: emails.append(text))
    body = {"email": "ann@example.com"}
    invited = client.post(f"{bluebird[0]}/invitations", json=body, headers=helen).json()["token"]
    question = {"question": "Is there a pension plan?"}
    assert client.post(f"{bluebird[0]}/conversations", json=question, headers=helen).is_success
    client.post("/api/v1/auth/forgot-password", json={"email": "helen@example.com"})
    link = emails[0].split("#")[1].split()[0]
    body = {"token": link, "password": "a brand new password"}
    client.post("/api/v1/auth/reset-password", json=body)
    records = str(read(client, bluebird, helen))
    assert "password_changed" in records
    assert not [x for x in (invited, link, "brand new", "pension") if x in records]


def test_only_admins_can_read_it(client, bluebird):
    headers = sign_in(client, "victor")
    assert client.get(f"{bluebird[0]}/audit-log", headers=headers).status_code == 403


@pytest.mark.parametrize("method", ["put", "patch", "post", "delete"])
def test_nobody_can_change_it(client, bluebird, helen, method):
    reply = getattr(client, method)(f"{bluebird[0]}/audit-log", headers=helen)
    assert reply.status_code == 405


def test_long_logs_have_pages(client, bluebird, helen, monkeypatch):
    monkeypatch.setattr(audit, "PAGE", 1)
    first, second = (read(client, bluebird, helen, page) for page in (1, 2))
    assert [first["entries"][0]["action"], first["has_more"]] == ["signed_in", True]
    assert [second["entries"][0]["action"], second["has_more"]] == ["organization_created", False]
