from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, Id


class Attempt(Base):
    """One counted try, such as a wrong password. It is forgotten when it expires."""

    __tablename__ = "attempts"

    id: Mapped[Id]
    # A hash of who tried and what. People sometimes type their password in the email box.
    key: Mapped[str] = mapped_column(String(64), index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
