"""Asks the language model two questions: one it can answer, and one it must refuse.

Run it from the backend folder: python -m scripts.check_model
"""

import uuid
from time import perf_counter

from app.rag.answer import write_answer
from app.rag.llm import LanguageModelUnavailable, get_language_model
from app.rag.search import FoundPassage

PASSAGES = [
    FoundPassage(uuid.uuid4(), name, None, text, 0)
    for name, text in [
        ("office-guide.txt", "The head office is open from 6 am to 10 pm. Parking is free."),
        ("travel-policy.pdf", "The hotel limit is 220 dollars per night. In New York it is 320."),
    ]
]

if __name__ == "__main__":
    model = get_language_model()
    print(f"Model: {model.name}")
    for question in ("What can I spend on a hotel in New York?", "Who is the chief executive?"):
        start = perf_counter()
        try:
            answer = write_answer(question, PASSAGES, model)
        except LanguageModelUnavailable as problem:
            raise SystemExit(f"Problem: {problem}") from None
        print(f"\nQuestion: {question}")
        print(f"Answer:   {answer.text or 'Not enough information'}")
        print(f"Sources:  {', '.join(source.filename for source in answer.sources) or 'none'}")
        print(f"Time:     {perf_counter() - start:.1f} seconds")
