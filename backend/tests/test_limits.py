from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import update

from app.core import mail
from app.main import app
from app.models import Attempt
from app.services import limits
from tests.helpers import PASSWORD, register, sign_in


def login(client, name="helen", password=PASSWORD):
    form = {"username": f"{name}@example.com", "password": password}
    return client.post("/api/v1/auth/login", data=form)


def guess(client, times=5, name="helen"):
    return [login(client, name, "a wrong password").status_code for _ in range(times)]


@pytest.fixture(autouse=True)
def people(client):
    register(client, "helen", "Bluebird Supply")
    register(client, "nadia", "Harbor Logistics")


def test_after_five_wrong_passwords_even_the_right_one_must_wait(client):
    assert guess(client) == [401] * 5
    refused = login(client)
    assert refused.status_code == 429
    assert refused.json()["detail"] == "Too many tries. Please wait 15 minutes."
    assert 0 < int(refused.headers["Retry-After"]) <= 900
    assert login(client, "nadia").status_code == 200


def test_unknown_email_is_limited_in_the_same_way(client):
    assert guess(client, 6, "nobody") == guess(client, 6) == [401] * 5 + [429]


def test_waiting_ends_the_limit(client, db):
    guess(client)
    db.execute(update(Attempt).values(expires_at=datetime.now(UTC) - timedelta(seconds=1)))
    assert login(client).status_code == 200


def test_signing_in_starts_the_count_again(client):
    for _ in range(3):
        assert guess(client, 4) == [401] * 4
        assert login(client).status_code == 200


def test_a_stranger_elsewhere_does_not_lock_the_person_out(client):
    stranger = TestClient(app, client=("203.0.113.9", 50000))
    assert guess(stranger, 6)[-1] == 429
    assert login(client).status_code == 200


def test_many_names_from_one_address_are_limited(client, monkeypatch):
    monkeypatch.setattr(limits, "SIGN_IN_ADDRESS", replace(limits.SIGN_IN_ADDRESS, maximum=3))
    assert [guess(client, 1, f"person{n}")[0] for n in range(4)] == [401, 401, 401, 429]


def test_one_person_is_protected_against_many_addresses(client, monkeypatch):
    monkeypatch.setattr(limits, "SIGN_IN_PERSON", replace(limits.SIGN_IN_PERSON, maximum=3))
    robots = [TestClient(app, client=(f"203.0.113.{n}", 50000)) for n in range(4)]
    assert [guess(robot, 1)[0] for robot in robots] == [401, 401, 401, 429]


def test_a_new_password_ends_the_wait(client, monkeypatch):
    emails = []
    monkeypatch.setattr(mail, "send", lambda to, subject, text: emails.append(text))
    guess(client, 6)
    client.post("/api/v1/auth/forgot-password", json={"email": "helen@example.com"})
    token = emails[0].split("#")[1].split()[0]
    body = {"token": token, "password": "a brand new password"}
    client.post("/api/v1/auth/reset-password", json=body)
    assert login(client, password="a brand new password").status_code == 200


NEW_ACCOUNT = {
    "full_name": "Ann Lee",
    "email": "ann@example.com",
    "password": PASSWORD,
    "organization_name": "Lee and Sons",
}


@pytest.mark.parametrize(
    "limit, path, body",
    [
        ("FORGOT_PASSWORD", "forgot-password", {"email": "nobody@example.com"}),
        ("REGISTER", "register", NEW_ACCOUNT),
    ],
)
def test_reset_emails_and_new_accounts_are_limited(client, monkeypatch, limit, path, body):
    monkeypatch.setattr(limits, limit, limits.Limit("test", 1, timedelta(minutes=1)))
    assert client.post(f"/api/v1/auth/{path}", json=body).is_success
    assert client.post(f"/api/v1/auth/{path}", json=body).status_code == 429


def test_questions_are_limited_for_each_person(client, model, monkeypatch):
    monkeypatch.setattr(limits, "ASK", replace(limits.ASK, maximum=2))
    headers = sign_in(client, "helen")
    me = client.get("/api/v1/auth/me", headers=headers).json()
    address = f"/api/v1/organizations/{me['memberships'][0]['organization_id']}"
    paths = ("ask", "conversations", "conversations")
    replies = [
        client.post(f"{address}/{path}", json={"question": "Where?"}, headers=headers).status_code
        for path in paths
    ]
    assert replies == [200, 201, 429]
