from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select, update

from app.models import Invitation
from tests.helpers import PASSWORD, register, sign_in

NOT_VALID = "This invitation is no longer valid. Ask for a new one."


@pytest.fixture
def bluebird(client):
    helen = register(client, "helen", "Bluebird Supply")
    return f"/api/v1/organizations/{helen['memberships'][0]['organization_id']}"


@pytest.fixture
def admin(client, bluebird):
    return sign_in(client, "helen")


def invite(client, bluebird, admin, name, role="member"):
    body = {"email": f"{name}@example.com", "role": role}
    return client.post(f"{bluebird}/invitations", json=body, headers=admin)


def join(client, token, name="Victor"):
    body = {"token": token, "full_name": name, "password": PASSWORD}
    return client.post("/api/v1/invitations/register", json=body)


@pytest.fixture
def victor(client, bluebird, admin):
    """Victor joined through an invitation. Returns his id."""
    assert join(client, invite(client, bluebird, admin, "victor").json()["token"]).is_success
    return client.get("/api/v1/auth/me", headers=sign_in(client, "victor")).json()["id"]


def test_new_person_joins_with_the_invited_email_and_role(client, bluebird, admin):
    token = invite(client, bluebird, admin, "victor").json()["token"]
    preview = client.post("/api/v1/invitations/preview", json={"token": token}).json()
    assert preview == {
        "organization_name": "Bluebird Supply",
        "email": "victor@example.com",
        "role": "member",
    }
    assert join(client, token).status_code == 204
    me = client.get("/api/v1/auth/me", headers=sign_in(client, "victor")).json()
    assert [(m["organization_name"], m["role"]) for m in me["memberships"]] == [
        ("Bluebird Supply", "member")
    ]


def test_person_with_an_account_joins_a_second_organization(client, bluebird, admin):
    register(client, "nadia", "Harbor Logistics")
    token = invite(client, bluebird, admin, "nadia", role="admin").json()["token"]
    assert join(client, token).status_code == 409
    nadia = sign_in(client, "nadia")
    accepted = client.post("/api/v1/invitations/accept", json={"token": token}, headers=nadia)
    assert accepted.status_code == 204
    assert len(client.get("/api/v1/auth/me", headers=nadia).json()["memberships"]) == 2


def test_invitation_works_only_for_the_invited_person(client, bluebird, admin):
    register(client, "nadia", "Harbor Logistics")
    token = invite(client, bluebird, admin, "victor").json()["token"]
    nadia = sign_in(client, "nadia")
    reply = client.post("/api/v1/invitations/accept", json={"token": token}, headers=nadia)
    assert reply.status_code == 403


def test_used_replaced_cancelled_and_expired_links_stop_working(client, db, bluebird, admin):
    used = invite(client, bluebird, admin, "used").json()["token"]
    assert join(client, used).status_code == 204
    replaced = invite(client, bluebird, admin, "twice").json()["token"]
    invite(client, bluebird, admin, "twice")
    cancelled = invite(client, bluebird, admin, "cancelled").json()
    address = f"{bluebird}/invitations/{cancelled['id']}"
    assert client.delete(address, headers=admin).status_code == 204
    expired = invite(client, bluebird, admin, "expired").json()["token"]
    db.execute(
        update(Invitation)
        .where(Invitation.email == "expired@example.com")
        .values(expires_at=datetime.now(UTC) - timedelta(minutes=1))
    )
    db.expire_all()
    for token in (used, replaced, cancelled["token"], expired, "invented"):
        reply = join(client, token)
        assert (reply.status_code, reply.json()["detail"]) == (404, NOT_VALID)


def test_link_secret_is_not_stored_or_listed(client, db, bluebird, admin):
    token = invite(client, bluebird, admin, "victor").json()["token"]
    assert token not in db.scalars(select(Invitation.token_hash)).all()
    listed = client.get(f"{bluebird}/invitations", headers=admin)
    assert listed.json()[0]["email"] == "victor@example.com"
    assert "token" not in listed.text


def test_member_cannot_be_invited_again(client, bluebird, admin, victor):
    assert invite(client, bluebird, admin, "victor").status_code == 409


def test_admin_can_change_a_role(client, bluebird, admin, victor):
    address = f"{bluebird}/members/{victor}"
    assert client.patch(address, json={"role": "admin"}, headers=admin).status_code == 204
    assert client.get(f"{bluebird}/members", headers=sign_in(client, "victor")).status_code == 200


def test_removed_member_loses_access_immediately(client, bluebird, admin, victor):
    headers = sign_in(client, "victor")
    assert client.get(bluebird, headers=headers).status_code == 200
    assert client.delete(f"{bluebird}/members/{victor}", headers=admin).status_code == 204
    assert client.get(bluebird, headers=headers).status_code == 404


def test_last_admin_must_stay(client, bluebird, admin, victor):
    helen = client.get("/api/v1/auth/me", headers=admin).json()["id"]
    address = f"{bluebird}/members/{helen}"
    assert client.patch(address, json={"role": "member"}, headers=admin).status_code == 409
    assert client.delete(address, headers=admin).status_code == 409
    client.patch(f"{bluebird}/members/{victor}", json={"role": "admin"}, headers=admin)
    assert client.delete(address, headers=admin).status_code == 204
