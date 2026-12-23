import re
import uuid

import pytest

from app.rag import embeddings
from app.rag.answer import Answer
from app.rag.search import FoundPassage
from evaluation import retrieval
from evaluation.answers import judge
from evaluation.retrieval import QUESTIONS, SIZES, Result
from tests.helpers import pretend_embed


@pytest.fixture(scope="module")
def samples():
    return retrieval.read_samples()


@pytest.mark.parametrize(("size", "overlap"), SIZES)
def test_every_answer_is_whole_in_at_least_one_passage(samples, size, overlap):
    passages = retrieval.make_passages(samples, size, overlap)
    for question in QUESTIONS:
        if "answer" in question:
            assert any(retrieval.is_right(p, question) for p in passages), question


def test_place_of_the_right_passage_is_found(samples, monkeypatch):
    monkeypatch.setattr(embeddings, "embed", pretend_embed)
    results = retrieval.ask_all(retrieval.make_passages(samples, 200, 40), with_title=True)
    assert [r.place is None for r in results] == ["answer" not in q for q in QUESTIONS]
    assert min(r.place for r in results if r.place) == 1


def test_summary_counts_correctly():
    results = [Result("a", 1, 0.8), Result("b", 4, 0.4), Result("c", None, 0.3)]
    numbers = retrieval.summary(results)
    assert (numbers["Top 1"], numbers["Top 3"]) == ("1/2 (50%)", "1/2 (50%)")
    assert (numbers["Top 5"], numbers["MRR"]) == ("2/2 (100%)", "0.62")


HOLIDAY = next(q for q in QUESTIONS if q["question"] == "How much holiday do I get?")
HANDBOOK = [FoundPassage(uuid.uuid4(), "employee-handbook.txt", None, "20 vacation days", 0.5)]
OTHER = [FoundPassage(uuid.uuid4(), "office-guide.txt", None, "Open from 6 am", 0.5)]


@pytest.mark.parametrize(
    ("question", "answer", "verdict"),
    [
        (HOLIDAY, Answer("You get 20 days. [1]", HANDBOOK), "correct"),
        (HOLIDAY, Answer("You get 200 days. [1]", HANDBOOK), "wrong"),
        (HOLIDAY, Answer("You get 20 days. [1]", OTHER), "wrong source"),
        (HOLIDAY, Answer(None, []), "wrongly refused"),
        ({"question": "Dogs?"}, Answer(None, []), "rightly refused"),
        ({"question": "Dogs?"}, Answer("Yes. [1]", OTHER), "invented"),
    ],
)
def test_answers_are_judged(question, answer, verdict):
    assert judge(question, answer) == verdict


def test_every_key_fact_is_in_the_documents(samples):
    for question in QUESTIONS:
        if "answer" in question:
            text = " ".join(page.text for page in samples[question["file"]])
            quote = " ".join(text.split())
            assert question["answer"] in quote
            assert re.search(rf"\b(?:{question['fact']})\b", question["answer"], re.IGNORECASE)
