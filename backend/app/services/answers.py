"""Finds passages and lets the model answer. Used by single questions and by conversations."""

from dataclasses import dataclass
from time import perf_counter

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import Problem
from app.models import Membership
from app.rag.answer import Answer, write_answer
from app.rag.embeddings import ModelUnavailable
from app.rag.llm import LanguageModel, LanguageModelUnavailable
from app.rag.search import search

NOT_ENOUGH = "There is not enough information in the documents you can read."


@dataclass
class TimedAnswer:
    answer: Answer
    search_seconds: float
    answer_seconds: float

    @property
    def text(self) -> str:
        return self.answer.text or NOT_ENOUGH


def answer_question(
    db: Session, membership: Membership, question: str, model: LanguageModel
) -> TimedAnswer:
    start = perf_counter()
    try:
        passages = search(db, membership, question, settings.answer_passages)
        db.commit()  # gives the database connection back while the model is writing
        found = perf_counter()
        answer = write_answer(question, passages, model)
    except (ModelUnavailable, LanguageModelUnavailable) as problem:
        raise Problem(503, str(problem)) from None
    return TimedAnswer(answer, round(found - start, 2), round(perf_counter() - found, 2))
