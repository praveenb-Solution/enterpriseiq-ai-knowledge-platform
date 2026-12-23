import pytest

from app.rag import embeddings
from evaluation import retrieval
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
