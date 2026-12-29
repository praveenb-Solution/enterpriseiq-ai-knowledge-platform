"""Rules for choosing a new password with a link from an email.

The link works once and for a short time. Only a hash of it is stored, so someone who can
read the database still cannot use it.
"""

import hashlib
import logging
import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, sessionmaker

from app.core import mail
from app.core.config import settings
from app.core.errors import Problem
from app.models import PasswordReset, RefreshToken, User
from app.security.passwords import hash_password
from app.services import audit, limits

log = logging.getLogger(__name__)

# Nobody can fill another person's mailbox by asking again and again.
WAIT = timedelta(minutes=1)


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def send_link(session_factory: sessionmaker, email: str) -> None:
    """Runs after the reply was sent. Does nothing when the email is unknown."""
    now = datetime.now(UTC)
    with session_factory() as db:
        user = db.scalar(select(User).where(User.email == email).with_for_update())
        if user is None or not user.is_active:
            return
        old = db.get(PasswordReset, user.id)
        if old and now - old.created_at < WAIT:
            return
        if old:
            db.delete(old)
            db.flush()
        token = secrets.token_urlsafe(32)
        db.add(
            PasswordReset(
                user_id=user.id,
                token_hash=_hash(token),
                expires_at=now + timedelta(minutes=settings.password_reset_minutes),
                created_at=now,
            )
        )
        db.commit()
        # The part after # is never sent to a server, so the secret stays out of its logs.
        sent = _send(
            email,
            "Choose a new EnterpriseIQ password",
            f"Hello {user.full_name},\n\n"
            "Someone asked for a new password for your EnterpriseIQ account. "
            "Open this link to choose one:\n\n"
            f"{settings.website_url}/reset-password#{token}\n\n"
            f"The link works once, for {settings.password_reset_minutes} minutes. "
            "If you did not ask for it, ignore this email. Your password stays the same.\n",
        )
        if not sent:  # let the person try again at once
            db.execute(delete(PasswordReset).where(PasswordReset.user_id == user.id))
            db.commit()


def use_link(db: Session, token: str, password: str, address: str) -> str:
    """Saves the new password and signs the person out everywhere. Returns their email."""
    row = db.scalar(
        select(PasswordReset).where(PasswordReset.token_hash == _hash(token)).with_for_update()
    )
    if row is None or row.expires_at < datetime.now(UTC):
        raise Problem(404, "This link is no longer valid. Ask for a new one.")
    user = db.get(User, row.user_id)
    user.password_hash = hash_password(password)
    db.delete(row)
    db.execute(delete(RefreshToken).where(RefreshToken.user_id == user.id))
    # Someone who guessed too often may sign in at once with the new password.
    limits.clear(db, limits.SIGN_IN, f"{user.email} {address}")
    limits.clear(db, limits.SIGN_IN_PERSON, user.email)
    audit.record(db, "password_changed", user.id)
    db.commit()
    return user.email


def confirm(email: str) -> None:
    _send(
        email,
        "Your EnterpriseIQ password was changed",
        "The password of your EnterpriseIQ account was just changed, "
        "and you were signed out on every device.\n\n"
        "If this was not you, choose a new password at once: "
        f"{settings.website_url}/forgot-password\n",
    )


def _send(to: str, subject: str, text: str) -> bool:
    try:
        mail.send(to, subject, text)
    except OSError as problem:  # also covers every SMTP error
        # Never log the text: it can hold the secret link.
        log.error("An email could not be sent: %s", type(problem).__name__)
        return False
    return True
