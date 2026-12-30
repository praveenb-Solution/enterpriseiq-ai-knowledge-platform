"""Totals for the admin dashboard. Every number is counted from saved rows when it is asked for.

Admins see totals, never the text of a question. Deleted conversations are not counted.
"""

import uuid
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo, available_timezones

from sqlalchemy import Date, cast, distinct, func, select, text
from sqlalchemy.orm import Session

from app.core.errors import Problem
from app.models import Conversation, Document, Message
from app.schemas.analytics import Analytics, DayNumbers, DocumentNumbers


def summarize(db: Session, organization_id: uuid.UUID, days: int, time_zone: str) -> Analytics:
    # A question asked at 8 pm in New York belongs to that day, although it is tomorrow in UTC.
    if time_zone not in available_timezones():
        raise Problem(422, "Unknown time zone.")
    zone = ZoneInfo(time_zone)
    first_day = datetime.now(zone).date() - timedelta(days=days - 1)

    # Every question has exactly one reply, so counting replies counts questions.
    in_period = (
        Conversation.organization_id == organization_id,
        Message.role == "assistant",
        Message.created_at >= datetime.combine(first_day, time(), zone),
    )
    numbers = (
        func.count().filter(Message.answered),
        func.count().filter(~Message.answered),
        func.percentile_cont(0.5).within_group(Message.seconds),
    )
    day = cast(func.timezone(time_zone, Message.created_at), Date)
    by_day = {
        row[0]: row[1:]
        for row in db.execute(
            select(day, *numbers)
            .select_from(Message)
            .join(Conversation, Conversation.id == Message.conversation_id)
            .where(*in_period)
            .group_by(text("1"))  # the first column, the day
        )
    }
    answered, refused, seconds, people, good, bad = db.execute(
        select(
            *numbers,
            func.count(distinct(Conversation.user_id)),
            func.count().filter(Message.feedback == "good"),
            func.count().filter(Message.feedback == "bad"),
        )
        .select_from(Message)
        .join(Conversation, Conversation.id == Message.conversation_id)
        .where(*in_period)
    ).one()
    status = dict(
        db.execute(
            select(Document.status, func.count())
            .where(Document.organization_id == organization_id)
            .group_by(Document.status)
        ).all()
    )
    calendar = [first_day + timedelta(days=number) for number in range(days)]
    return Analytics(
        questions=answered + refused,
        answered=answered,
        people=people,
        typical_seconds=seconds,
        good=good,
        bad=bad,
        days=[
            DayNumbers(day=d, answered=row[0], refused=row[1], typical_seconds=row[2])
            for d in calendar
            for row in [by_day.get(d, (0, 0, None))]
        ],
        documents=DocumentNumbers(
            ready=status.get("ready", 0),
            waiting=status.get("uploaded", 0) + status.get("processing", 0),
            failed=status.get("failed", 0),
        ),
    )
