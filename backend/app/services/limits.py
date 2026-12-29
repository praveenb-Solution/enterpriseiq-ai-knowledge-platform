"""Limits how often something can be tried, for example a password.

The tries are counted in the database, so a restart of the API does not forget them.
"""

import hashlib
import math
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.errors import Problem
from app.models import Attempt


@dataclass(frozen=True)
class Limit:
    name: str
    maximum: int
    window: timedelta

    def key(self, who: object) -> str:
        return hashlib.sha256(f"{self.name}: {who}".encode()).hexdigest()


QUARTER = timedelta(minutes=15)
# Only wrong passwords count. The first limit is for one person at one internet address,
# so a stranger somewhere else cannot easily lock that person out.
SIGN_IN = Limit("sign-in", 5, QUARTER)
SIGN_IN_PERSON = Limit("sign-in person", 50, QUARTER)
SIGN_IN_ADDRESS = Limit("sign-in address", 30, QUARTER)
FORGOT_PASSWORD = Limit("forgot password", 10, QUARTER)
REGISTER = Limit("register", 10, timedelta(hours=1))
ASK = Limit("ask", 30, timedelta(minutes=10))  # for each person: every answer is hard work


def count(db: Session, *uses: tuple[Limit, object]) -> list[uuid.UUID]:
    """Counts one try for each limit, or refuses when one of them is reached."""
    now = datetime.now(UTC)
    keys = {limit.key(who): limit for limit, who in uses}
    for key in sorted(keys):
        # Tries for the same key wait for each other here, so none is missed.
        db.execute(select(func.pg_advisory_xact_lock(func.hashtext(key))))
    wait = timedelta(0)
    for key, limit in keys.items():
        current = select(Attempt.expires_at).where(Attempt.key == key, Attempt.expires_at > now)
        ends = db.scalars(current.order_by(Attempt.expires_at)).all()
        if len(ends) >= limit.maximum:
            wait = max(wait, ends[-limit.maximum] - now)
    if wait:
        minutes = math.ceil(wait.total_seconds() / 60)
        raise Problem(
            429,
            f"Too many tries. Please wait {minutes} minute{'s' if minutes > 1 else ''}.",
            {"Retry-After": str(math.ceil(wait.total_seconds()))},
        )
    old = select(Attempt.id).where(Attempt.expires_at < now).limit(100)
    db.execute(delete(Attempt).where(Attempt.id.in_(old.with_for_update(skip_locked=True))))
    attempts = [
        Attempt(id=uuid.uuid4(), key=key, expires_at=now + limit.window)
        for key, limit in keys.items()
    ]
    ids = [attempt.id for attempt in attempts]
    db.add_all(attempts)
    db.commit()
    return ids


def undo(db: Session, attempts: list[uuid.UUID]) -> None:
    db.execute(delete(Attempt).where(Attempt.id.in_(attempts)))


def clear(db: Session, limit: Limit, who: object) -> None:
    db.execute(delete(Attempt).where(Attempt.key == limit.key(who)))
