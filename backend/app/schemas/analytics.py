from datetime import date

from pydantic import BaseModel


class DayNumbers(BaseModel):
    day: date
    answered: int
    refused: int  # the documents did not hold an answer
    typical_seconds: float | None  # the median: half of the answers were faster


class DocumentNumbers(BaseModel):
    ready: int
    waiting: int
    failed: int


class Analytics(BaseModel):
    questions: int
    answered: int
    people: int  # how many different people asked
    typical_seconds: float | None
    good: int
    bad: int
    days: list[DayNumbers]  # every day of the period, also the quiet ones
    documents: DocumentNumbers  # all documents, not only new ones
