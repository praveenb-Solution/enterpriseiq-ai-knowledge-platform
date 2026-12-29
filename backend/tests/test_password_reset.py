import logging
import smtplib
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select, update

from app.core import mail
from app.models import PasswordReset, RefreshToken, User
from tests.helpers import PASSWORD, register

NEW = "a brand new password"
HELEN = "helen@example.com"


@pytest.fixture(autouse=True)
def outbox(client, monkeypatch):
    """Collects the emails instead of sending them."""
    register(client, "helen", "Bluebird Supply")
    emails = []
    monkeypatch.setattr(mail, "send", lambda to, subject, text: emails.append((to, text)))
    return emails


def forgot(client, email=HELEN):
    return client.post("/api/v1/auth/forgot-password", json={"email": email})


def reset(client, token, password=NEW):
    body = {"token": token, "password": password}
    return client.post("/api/v1/auth/reset-password", json=body)


def sign_in(client, password):
    form = {"username": HELEN, "password": password}
    return client.post("/api/v1/auth/login", data=form).status_code


def token_in(outbox):
    return outbox[-1][1].split("/reset-password#")[1].split()[0]


def test_link_from_the_email_changes_the_password(client, outbox):
    assert forgot(client, "Helen@Example.com").status_code == 202
    assert reset(client, token_in(outbox)).status_code == 204
    assert (sign_in(client, NEW), sign_in(client, PASSWORD)) == (200, 401)
    assert outbox[-1][0] == HELEN and "was just changed" in outbox[-1][1]


def test_unknown_email_gets_the_same_reply_and_no_email(client, outbox):
    known, unknown = forgot(client), forgot(client, "nobody@example.com")
    assert (known.status_code, known.content) == (unknown.status_code, unknown.content)
    assert [to for to, _ in outbox] == [HELEN]


def test_link_works_only_once(client, outbox):
    forgot(client)
    token = token_in(outbox)
    reset(client, token)
    assert reset(client, token, "another long password").status_code == 404
    assert sign_in(client, NEW) == 200


def test_expired_and_wrong_links_are_refused(client, db, outbox):
    forgot(client)
    db.execute(update(PasswordReset).values(expires_at=datetime.now(UTC) - timedelta(seconds=1)))
    for token in (token_in(outbox), "wrong", ""):
        assert reset(client, token).status_code == 404
    assert sign_in(client, PASSWORD) == 200


def test_short_password_does_not_use_up_the_link(client, outbox):
    forgot(client)
    assert reset(client, token_in(outbox), "short").status_code == 422
    assert reset(client, token_in(outbox)).status_code == 204


def test_reset_signs_out_every_device(client, db, outbox):
    sign_in(client, PASSWORD)
    forgot(client)
    reset(client, token_in(outbox))
    assert db.scalar(select(func.count()).select_from(RefreshToken)) == 0


def test_asking_again_waits_a_minute_and_then_replaces_the_link(client, db, outbox):
    forgot(client)
    forgot(client)
    assert len(outbox) == 1
    first = token_in(outbox)
    db.execute(update(PasswordReset).values(created_at=datetime.now(UTC) - timedelta(minutes=2)))
    forgot(client)
    assert len(outbox) == 2
    assert reset(client, first).status_code == 404
    assert reset(client, token_in(outbox)).status_code == 204


def test_only_a_hash_is_stored(client, db, outbox):
    forgot(client)
    assert token_in(outbox) != db.scalar(select(PasswordReset.token_hash))


def test_blocked_person_gets_no_email(client, db, outbox):
    db.execute(update(User).values(is_active=False))
    assert forgot(client).status_code == 202
    assert outbox == []


def test_mail_problem_is_logged_without_the_link(client, db, monkeypatch, caplog):
    texts = []

    def broken(to, subject, text):
        texts.append(text)
        raise smtplib.SMTPServerDisconnected("gone")

    monkeypatch.setattr(mail, "send", broken)
    with caplog.at_level(logging.INFO):
        assert forgot(client).status_code == 202
    assert "SMTPServerDisconnected" in caplog.text
    assert texts[0].split("#")[1].split()[0] not in caplog.text
    assert db.scalar(select(func.count()).select_from(PasswordReset)) == 0
