"""Keeps people signed in, using refresh tokens that work only once.

Each refresh swaps the old token for a new one. If an old token appears again later,
someone may have copied it, so the whole session is ended.
"""

import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import RefreshToken, User

# Two browser tabs may refresh at the same moment. That is not an attack.
GRACE = timedelta(seconds=10)


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _add_token(db: Session, user_id: uuid.UUID, session_id: uuid.UUID, expires: datetime) -> str:
    token = secrets.token_urlsafe(32)
    db.add(
        RefreshToken(
            user_id=user_id, session_id=session_id, token_hash=_hash(token), expires_at=expires
        )
    )
    return token


def start(db: Session, user: User) -> str:
    """Begin a session at sign-in, and clear out this person's expired ones."""
    now = datetime.now(UTC)
    db.execute(
        delete(RefreshToken).where(RefreshToken.user_id == user.id, RefreshToken.expires_at < now)
    )
    expires = now + timedelta(days=settings.refresh_token_days)
    token = _add_token(db, user.id, uuid.uuid4(), expires)
    db.commit()
    return token


def refresh(db: Session, token: str) -> tuple[User, str] | None:
    """Swap a token for a new one. Returns None if the person must sign in again."""
    now = datetime.now(UTC)
    row = db.scalar(
        select(RefreshToken).where(RefreshToken.token_hash == _hash(token)).with_for_update()
    )
    if row is None:
        return None
    user = db.get(User, row.user_id)
    reused = row.used_at is not None and now - row.used_at > GRACE
    if reused or row.expires_at < now or not user.is_active:
        _end(db, row.session_id)
        return None
    row.used_at = row.used_at or now
    # The new token keeps the original end date, so a session never lasts forever.
    new_token = _add_token(db, user.id, row.session_id, row.expires_at)
    db.commit()
    return user, new_token


def end(db: Session, token: str) -> None:
    row = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == _hash(token)))
    if row:
        _end(db, row.session_id)


def _end(db: Session, session_id: uuid.UUID) -> None:
    db.execute(delete(RefreshToken).where(RefreshToken.session_id == session_id))
    db.commit()
