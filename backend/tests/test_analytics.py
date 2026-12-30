import uuid
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from app.models import Conversation, Message
from tests.helpers import register, sign_in, upload


@pytest.fixture
def add(db, bluebird):
    """Saves one question with its reply, asked some days ago."""

    def save(person="victor", answered=True, seconds=5.0, feedback=None, when=None, place=None):
        conversation = Conversation(
            organization_id=uuid.UUID(place or bluebird[0].split("/")[-1]),
            user_id=uuid.UUID(bluebird[1][person]),
            title="Secret question",
        )
        db.add(conversation)
        db.flush()
        shared = {"conversation_id": conversation.id, "created_at": when or datetime.now(UTC)}
        reply = {"answered": answered, "seconds": seconds, "feedback": feedback}
        db.add(Message(position=1, role="user", content="Secret question", **shared))
        db.add(Message(position=2, role="assistant", content="Reply", **shared, **reply))
        db.commit()
        return conversation

    return save


def read(client, bluebird, headers, **choices):
    reply = client.get(f"{bluebird[0]}/analytics", params=choices, headers=headers)
    assert reply.status_code == 200, reply.text
    return reply.json()


def test_empty_organization_has_zeros_and_every_day(client, bluebird, helen):
    result = read(client, bluebird, helen, days=7)
    assert (result["questions"], result["people"], result["typical_seconds"]) == (0, 0, None)
    assert len(result["days"]) == 7
    assert result["days"][-1]["day"] == str(datetime.now(UTC).date())


def test_numbers_match_the_saved_questions(client, bluebird, helen, add):
    now = datetime.now(UTC)
    add("victor", seconds=2, feedback="good")
    add("victor", seconds=4, feedback="bad")
    add("maya", answered=False, seconds=9)
    add("maya", seconds=30, when=now - timedelta(days=2))
    add("maya", when=now - timedelta(days=40))
    result = read(client, bluebird, helen, days=7)
    names = ("questions", "answered", "people", "typical_seconds", "good", "bad")
    assert [result[name] for name in names] == [4, 3, 2, 6.5, 1, 1]
    today, earlier = result["days"][-1], result["days"][-3]
    assert (today["answered"], today["refused"], today["typical_seconds"]) == (2, 1, 4)
    assert (earlier["answered"], earlier["refused"]) == (1, 0)
    assert read(client, bluebird, helen, days=90)["questions"] == 5


def test_a_real_question_is_counted_until_it_is_deleted(client, bluebird, base, helen, model):
    upload(client, base, helen)
    conversations = f"{bluebird[0]}/conversations"
    body = {"question": "When does the office close?"}
    started = client.post(conversations, json=body, headers=helen).json()
    assert read(client, bluebird, helen)["answered"] == 1
    client.delete(f"{conversations}/{started['id']}", headers=helen)
    assert read(client, bluebird, helen)["questions"] == 0


def test_days_follow_the_clock_of_the_reader(client, bluebird, helen, add):
    zone = ZoneInfo("America/New_York")
    late = datetime.now(zone).replace(hour=23, minute=30) - timedelta(days=1)
    add(when=late)
    result = read(client, bluebird, helen, days=7, time_zone="America/New_York")
    assert [day["day"] for day in result["days"] if day["answered"]] == [str(late.date())]


def test_other_organizations_are_not_counted(client, bluebird, helen, add):
    nadia = register(client, "nadia", "Harbor Logistics")
    add(place=nadia["memberships"][0]["organization_id"])
    assert read(client, bluebird, helen)["questions"] == 0


def test_documents_are_counted_by_status(client, bluebird, base, helen):
    upload(client, base, helen)
    upload(client, base, helen, name="empty.txt", data=b" ")
    assert read(client, bluebird, helen)["documents"] == {"ready": 1, "waiting": 0, "failed": 1}


def test_no_question_text_is_shown(client, bluebird, helen, add):
    add()
    assert "Secret" not in str(read(client, bluebird, helen))


def test_only_admins_can_read_it(client, bluebird):
    headers = sign_in(client, "victor")
    assert client.get(f"{bluebird[0]}/analytics", headers=headers).status_code == 403


@pytest.mark.parametrize("wrong", [{"days": 0}, {"days": 91}, {"time_zone": "Mars/Base"}])
def test_wrong_choices_are_refused(client, bluebird, helen, wrong):
    reply = client.get(f"{bluebird[0]}/analytics", params=wrong, headers=helen)
    assert reply.status_code == 422
