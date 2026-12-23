import pytest
from sqlalchemy import update

from app.models import Document
from app.rag import embeddings
from tests.helpers import register, sign_in, upload

PARKING = b"Visitors park behind the main building."
SALARY = b"The salary of the director is secret."


@pytest.fixture
def ask(client, bluebird):
    def send(person, question="What is the salary of the director?", **options):
        body = {"question": question, **options}
        return client.post(f"{bluebird[0]}/search", json=body, headers=sign_in(client, person))

    return send


def found(reply):
    assert reply.status_code == 200, reply.text
    return [passage["filename"] for passage in reply.json()]


def test_best_passage_comes_first_with_its_source(client, base, helen, ask):
    upload(client, base, helen, "parking.txt", PARKING)
    salary = upload(client, base, helen, "salary.txt", SALARY).json()
    first, second = ask("helen").json()
    assert first["document_id"] == salary["id"]
    assert first["content"] == SALARY.decode()
    assert 1 >= first["score"] > second["score"]


def test_people_find_only_what_they_may_read(client, bluebird, base, helen, ask):
    upload(client, base, helen, "private.txt", SALARY)
    victor = [bluebird[1]["victor"]]
    upload(client, base, helen, "victor.txt", SALARY + b" For Victor.", reader_ids=victor)
    upload(client, base, helen, "everyone.txt", PARKING, visibility="organization")
    assert sorted(found(ask("helen"))) == ["everyone.txt", "private.txt", "victor.txt"]
    assert sorted(found(ask("victor"))) == ["everyone.txt", "victor.txt"]
    assert found(ask("maya")) == ["everyone.txt"]


def test_hidden_passages_do_not_use_up_the_limit(client, base, helen, ask):
    for number in range(3):
        upload(client, base, helen, f"{number}.txt", SALARY + str(number).encode())
    upload(client, base, helen, "parking.txt", PARKING, visibility="organization")
    assert found(ask("maya", limit=1)) == ["parking.txt"]
    assert len(found(ask("helen", limit=2))) == 2


def test_access_that_was_taken_away_stops_working_at_once(client, base, helen, ask):
    document = upload(client, base, helen, "a.txt", SALARY, visibility="organization").json()["id"]
    assert found(ask("maya")) == ["a.txt"]
    body = {"visibility": "restricted"}
    client.put(f"{base}/{document}/access", json=body, headers=helen)
    assert found(ask("maya")) == []


def test_another_organization_is_never_searched(client, base, helen):
    upload(client, base, helen, "salary.txt", SALARY, visibility="organization")
    other = register(client, "nadia", "Harbor Logistics")["memberships"][0]["organization_id"]
    address = f"/api/v1/organizations/{other}/search"
    reply = client.post(address, json={"question": "salary"}, headers=sign_in(client, "nadia"))
    assert found(reply) == []


@pytest.mark.parametrize("change", [{"status": "processing"}, {"embedding_model": "another"}])
def test_unfinished_and_outdated_documents_are_skipped(client, db, base, helen, ask, change):
    upload(client, base, helen, "salary.txt", SALARY)
    db.execute(update(Document).values(**change))
    assert found(ask("helen")) == []


@pytest.mark.parametrize("body", [{"question": "  "}, {"question": "x" * 501}, {"limit": 21}])
def test_bad_requests_are_refused(ask, body):
    assert ask("helen", **body).status_code == 422


def test_missing_model_gives_a_clear_message(ask, monkeypatch):
    def unavailable(texts):
        raise embeddings.ModelUnavailable("The search model is not installed.")

    monkeypatch.setattr(embeddings, "embed", unavailable)
    reply = ask("helen")
    assert reply.status_code == 503
    assert reply.json()["detail"] == "The search model is not installed."
