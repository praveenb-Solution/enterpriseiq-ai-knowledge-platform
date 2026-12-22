from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select, update

from app.api.auth import COOKIE_NAME
from app.models import RefreshToken, User
from tests.helpers import PASSWORD, register, sign_in


@pytest.fixture(autouse=True)
def signed_in(client):
    register(client, "helen", "Bluebird Supply")
    sign_in(client, "helen")


def refresh(client, token=None):
    if token:
        client.cookies.clear()
        client.cookies.set(COOKIE_NAME, token)
    return client.post("/api/v1/auth/refresh")


def count_tokens(db):
    return db.scalar(select(func.count()).select_from(RefreshToken))


def test_refresh_gives_a_working_access_token(client):
    token = refresh(client).json()["access_token"]
    reply = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert reply.json()["email"] == "helen@example.com"


def test_cookie_is_protected(client):
    form = {"username": "helen@example.com", "password": PASSWORD}
    cookie = client.post("/api/v1/auth/login", data=form).headers["set-cookie"]
    for rule in ("HttpOnly", "SameSite=strict", "Path=/api/v1/auth"):
        assert rule in cookie


def test_only_a_hash_is_stored(client, db):
    assert client.cookies[COOKIE_NAME] not in db.scalars(select(RefreshToken.token_hash)).all()


def test_two_tabs_can_refresh_at_the_same_moment(client):
    first = client.cookies[COOKIE_NAME]
    assert refresh(client, first).status_code == 200
    assert refresh(client, first).status_code == 200


def test_using_an_old_token_later_ends_the_whole_session(client, db):
    old = client.cookies[COOKIE_NAME]
    new = refresh(client).cookies[COOKIE_NAME]
    a_minute_ago = datetime.now(UTC) - timedelta(minutes=1)
    db.execute(
        update(RefreshToken).where(RefreshToken.used_at.is_not(None)).values(used_at=a_minute_ago)
    )
    assert refresh(client, old).status_code == 401
    assert refresh(client, new).status_code == 401
    assert count_tokens(db) == 0


def test_expired_session_must_sign_in_again(client, db):
    db.execute(update(RefreshToken).values(expires_at=datetime.now(UTC) - timedelta(minutes=1)))
    assert refresh(client).status_code == 401


def test_refreshing_does_not_extend_the_end_date(client, db):
    refresh(client)
    assert len(set(db.scalars(select(RefreshToken.expires_at)))) == 1


def test_deactivated_person_cannot_refresh(client, db):
    db.execute(update(User).values(is_active=False))
    db.expire_all()
    assert refresh(client).status_code == 401


def test_signing_out_ends_the_session(client, db):
    token = client.cookies[COOKIE_NAME]
    assert client.post("/api/v1/auth/logout").status_code == 204
    assert COOKIE_NAME not in client.cookies
    assert refresh(client, token).status_code == 401
    assert count_tokens(db) == 0


def test_refresh_without_a_cookie_is_refused(client):
    client.cookies.clear()
    assert refresh(client).status_code == 401
