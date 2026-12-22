import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from sqlalchemy import func, select

from app.core.config import settings
from app.models import Organization, User

HELEN = {
    "full_name": "Helen Park",
    "email": "Helen@Bluebird.example",
    "password": "correct horse battery",
    "organization_name": "Bluebird Supply",
}


def login(client, email="helen@bluebird.example", password=HELEN["password"]):
    return client.post("/api/v1/auth/login", data={"username": email, "password": password})


def me(client, token):
    return client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})


def make_token(user_id, secret=settings.jwt_secret, minutes=5, kind="access"):
    expires = datetime.now(UTC) + timedelta(minutes=minutes)
    return jwt.encode({"sub": str(user_id), "type": kind, "exp": expires}, secret, "HS256")


@pytest.fixture
def helen(client):
    reply = client.post("/api/v1/auth/register", json=HELEN)
    assert reply.status_code == 201, reply.text
    return reply.json()


def test_new_person_becomes_admin_of_their_organization(helen):
    assert helen["email"] == "helen@bluebird.example"
    assert helen["memberships"][0]["organization_name"] == "Bluebird Supply"
    assert helen["memberships"][0]["role"] == "admin"
    assert helen["is_super_admin"] is False


def test_password_is_stored_only_as_a_hash(db, helen):
    stored = db.scalar(select(User.password_hash))
    assert stored.startswith("$argon2id$")
    assert HELEN["password"] not in stored
    assert "password" not in str(helen)


def test_nobody_can_register_as_super_admin(client):
    reply = client.post("/api/v1/auth/register", json={**HELEN, "is_super_admin": True})
    assert reply.json()["is_super_admin"] is False


@pytest.mark.parametrize(
    "change", [{"organization_name": "Another Company"}, {"email": "other@bluebird.example"}]
)
def test_taken_email_or_organization_is_refused(client, db, helen, change):
    assert client.post("/api/v1/auth/register", json={**HELEN, **change}).status_code == 409
    assert db.scalar(select(func.count()).select_from(User)) == 1
    assert db.scalar(select(func.count()).select_from(Organization)) == 1


@pytest.mark.parametrize(
    "change", [{"password": "short"}, {"email": "not-an-email"}, {"full_name": "  "}]
)
def test_bad_registration_details_are_refused(client, change):
    assert client.post("/api/v1/auth/register", json={**HELEN, **change}).status_code == 422


def test_sign_in_and_read_profile(client, helen):
    token = login(client, email="HELEN@bluebird.example").json()["access_token"]
    assert me(client, token).json() == helen


def test_wrong_password_and_unknown_email_look_the_same(client, helen):
    wrong = login(client, password="wrong password here")
    unknown = login(client, email="nobody@bluebird.example")
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_bad_tokens_are_refused(client, helen):
    bad_tokens = [
        "not-a-token",
        make_token(helen["id"], minutes=-1),
        make_token(helen["id"], secret="another-secret-that-is-32-characters-long"),
        make_token(helen["id"], kind="refresh"),
        make_token(uuid.uuid4()),
    ]
    assert me(client, make_token(helen["id"])).status_code == 200
    assert [me(client, token).status_code for token in bad_tokens] == [401] * 5
    assert client.get("/api/v1/auth/me").status_code == 401


def test_deactivated_person_loses_access_immediately(client, db, helen):
    token = login(client).json()["access_token"]
    db.scalar(select(User)).is_active = False
    db.commit()
    assert me(client, token).status_code == 401
    assert login(client).status_code == 401
