import uuid

import pytest
from sqlalchemy import func, select

from app.models import Conversation, Message, MessageSource
from app.rag.llm import LanguageModelUnavailable
from tests.helpers import reply, sign_in, upload

PARKING = b"Visitors park behind the main building."
QUESTION = {"question": "Where do visitors park?"}


@pytest.fixture
def chats(bluebird, model):
    return f"{bluebird[0]}/conversations"


@pytest.fixture
def parking(client, base, helen):
    """The address of a document that everyone may read."""
    document = upload(client, base, helen, "parking.txt", PARKING, visibility="organization")
    return f"{base}/{document.json()['id']}"


@pytest.fixture
def victor(client, bluebird):
    return sign_in(client, "victor")


def start(client, chats, headers, body=QUESTION):
    result = client.post(chats, json=body, headers=headers)
    assert result.status_code == 201, result.text
    return result.json()


def test_question_and_answer_are_saved_in_order(client, chats, parking, victor, model):
    chat = start(client, chats, victor)
    model.reply = reply(found=False)
    body = {"question": "Who is the director?"}
    client.post(f"{chats}/{chat['id']}/messages", json=body, headers=victor)

    saved = client.get(f"{chats}/{chat['id']}", headers=victor).json()
    assert saved["title"] == "Where do visitors park?"
    assert [m["role"] for m in saved["messages"]] == ["user", "assistant"] * 2
    first, second = saved["messages"][1], saved["messages"][3]
    assert (first["content"], first["answered"]) == ("Visitors park behind the building. [1]", True)
    assert (first["sources"][0]["number"], first["sources"][0]["filename"]) == (1, "parking.txt")
    assert first["sources"][0]["content"] == PARKING.decode()
    assert (second["answered"], second["sources"]) == (False, [])
    assert [c["id"] for c in client.get(chats, headers=victor).json()] == [chat["id"]]


def test_nobody_else_can_open_or_change_a_conversation(client, chats, parking, victor, helen):
    chat = start(client, chats, victor)
    address, answer = f"{chats}/{chat['id']}", chat["messages"][1]["id"]
    assert client.get(chats, headers=helen).json() == []
    for method, path, body in [
        ("GET", address, None),
        ("DELETE", address, None),
        ("POST", f"{address}/messages", QUESTION),
        ("PUT", f"{address}/messages/{answer}/feedback", {"feedback": "bad"}),
    ]:
        assert client.request(method, path, json=body, headers=helen).status_code == 404
    assert len(client.get(address, headers=victor).json()["messages"]) == 2


def test_sources_disappear_when_access_is_taken_away(client, chats, parking, victor, helen):
    address = f"{chats}/{start(client, chats, victor)['id']}"
    client.put(f"{parking}/access", json={"visibility": "restricted"}, headers=helen)
    assert client.get(address, headers=victor).json()["messages"][1]["sources"] == []


def test_deleting_a_document_deletes_its_saved_text(client, db, chats, parking, victor, helen):
    address = f"{chats}/{start(client, chats, victor)['id']}"
    assert client.delete(parking, headers=helen).status_code == 204
    assert db.scalar(select(func.count()).select_from(MessageSource)) == 0
    assert client.get(address, headers=victor).json()["messages"][1]["sources"] == []


def test_nothing_is_saved_when_the_model_fails(client, db, chats, parking, victor, model):
    model.reply = LanguageModelUnavailable("The AI model is not running.")
    assert client.post(chats, json=QUESTION, headers=victor).status_code == 503
    assert db.scalar(select(func.count()).select_from(Conversation)) == 0


def test_answer_is_refused_if_access_ends_while_it_is_written(
    client, db, chats, parking, victor, helen, model
):
    write = model.complete

    def slow(*args):
        client.put(f"{parking}/access", json={"visibility": "restricted"}, headers=helen)
        return write(*args)

    model.complete = slow
    assert client.post(chats, json=QUESTION, headers=victor).status_code == 409
    assert db.scalar(select(func.count()).select_from(Message)) == 0


def test_feedback_can_be_given_changed_and_removed(client, chats, parking, victor):
    chat = start(client, chats, victor)
    question, answer = (message["id"] for message in chat["messages"])
    address = f"{chats}/{chat['id']}"
    for feedback in ("good", "bad", None):
        path = f"{address}/messages/{answer}/feedback"
        assert client.put(path, json={"feedback": feedback}, headers=victor).status_code == 204
        saved = client.get(address, headers=victor).json()
        assert saved["messages"][1]["feedback"] == feedback
    for message, feedback, status in [
        (question, "good", 404),
        (uuid.uuid4(), "good", 404),
        (answer, "great", 422),
    ]:
        path = f"{address}/messages/{message}/feedback"
        assert client.put(path, json={"feedback": feedback}, headers=victor).status_code == status


def test_conversation_can_be_deleted(client, db, chats, parking, victor):
    address = f"{chats}/{start(client, chats, victor)['id']}"
    assert client.delete(address, headers=victor).status_code == 204
    assert client.get(address, headers=victor).status_code == 404
    assert db.scalar(select(func.count()).select_from(Message)) == 0


def test_removed_member_loses_their_conversations(client, db, bluebird, chats, parking, victor):
    start(client, chats, victor)
    organization, ids = bluebird
    client.delete(f"{organization}/members/{ids['victor']}", headers=sign_in(client, "helen"))
    assert db.scalar(select(func.count()).select_from(Conversation)) == 0


def test_long_question_gets_a_short_title(client, chats, parking, victor):
    title = start(client, chats, victor, {"question": "Where " * 50})["title"]
    assert len(title) <= 80 and title.endswith("…")
