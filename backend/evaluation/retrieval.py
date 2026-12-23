"""Measures how often the search finds the passage that holds the right answer.

It compares passage sizes on the sample documents, prints a table and saves it in docs/evaluation.
Run it from the backend folder: python -m evaluation.retrieval
"""

import json
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median

from app.core.config import PROJECT_ROOT, settings
from app.ingestion.chunk import split_document
from app.ingestion.extract import Page, extract
from app.rag import embeddings

SAMPLES = PROJECT_ROOT / "sample_documents"
REPORT = PROJECT_ROOT / "docs" / "evaluation" / "retrieval-results.md"
QUESTIONS = json.loads(Path(__file__).with_name("questions.json").read_text(encoding="utf-8"))
SIZES = [(800, 120), (400, 60), (200, 40)]  # passage size and overlap, in characters


@dataclass
class Passage:
    file: str
    content: str


@dataclass
class Result:
    question: str
    place: int | None  # where the first right passage came, or None if there is no answer
    best_score: float


def read_samples() -> dict[str, list[Page]]:
    files = sorted(p for p in SAMPLES.iterdir() if p.suffix in {".pdf", ".docx", ".txt"})
    return {path.name: extract(path.read_bytes()) for path in files}


def make_passages(samples: dict[str, list[Page]], size: int, overlap: int) -> list[Passage]:
    return [
        Passage(file, chunk.content)
        for file, pages in samples.items()
        for chunk in split_document(pages, size, overlap)
    ]


def is_right(passage: Passage, question: dict) -> bool:
    text = " ".join(passage.content.split())
    return passage.file == question["file"] and question["answer"] in text


def rank_all(passages: list[Passage], with_title: bool) -> list[list[tuple[float, Passage]]]:
    """For each question, all passages with their score, best first."""
    texts = [
        embeddings.searchable_text(p.file, p.content) if with_title else p.content for p in passages
    ]
    vectors = embeddings.embed(texts)
    rankings = []
    for vector in embeddings.embed([q["question"] for q in QUESTIONS]):
        scores = [sum(a * b for a, b in zip(vector, other, strict=True)) for other in vectors]
        rankings.append(sorted(zip(scores, passages, strict=True), key=lambda pair: -pair[0]))
    return rankings


def ask_all(passages: list[Passage], with_title: bool) -> list[Result]:
    results = []
    for question, ranked in zip(QUESTIONS, rank_all(passages, with_title), strict=True):
        place = None
        if "answer" in question:
            place = next(n for n, (_, p) in enumerate(ranked, 1) if is_right(p, question))
        results.append(Result(question["question"], place, ranked[0][0]))
    return results


def summary(results: list[Result]) -> dict[str, str]:
    places = [r.place for r in results if r.place]
    share = {n: sum(place <= n for place in places) for n in (1, 3, 5)}
    known = [r.best_score for r in results if r.place]
    unknown = [r.best_score for r in results if not r.place]
    return {
        **{f"Top {n}": f"{count}/{len(places)} ({count / len(places):.0%})"
           for n, count in share.items()},
        "MRR": f"{mean(1 / place for place in places):.2f}",
        "Score, answer exists (lowest / middle)": f"{min(known):.2f} / {median(known):.2f}",
        "Score, no answer (middle / highest)": f"{median(unknown):.2f} / {max(unknown):.2f}",
    }  # fmt: skip


def main() -> None:
    samples = read_samples()
    rows, details = [], []
    for size, overlap in SIZES:
        passages = make_passages(samples, size, overlap)
        for with_title in (False, True):
            results = ask_all(passages, with_title)
            name = f"{size} characters" + (", with title" if with_title else "")
            rows.append({"Setting": name, "Passages": str(len(passages)), **summary(results)})
            missed = [f"{r.question} (place {r.place})" for r in results if r.place and r.place > 3]
            details.append(f"- {name}: {'; '.join(missed) or 'none'}")

    answerable = sum("answer" in question for question in QUESTIONS)
    table = [
        "| " + " | ".join(rows[0]) + " |",
        "| " + " | ".join("---" for _ in rows[0]) + " |",
        *("| " + " | ".join(row.values()) + " |" for row in rows),
    ]
    report = "\n".join([
        "# How well does the search find answers?",
        "",
        f"Model: `{settings.embedding_model}`. {len(samples)} invented documents, {answerable} "
        f"questions with a known answer and {len(QUESTIONS) - answerable} without one.",
        "",
        "Top 3 means: the passage with the answer was among the first three. MRR is 1.00 when it "
        "is always first. Created by `python -m evaluation.retrieval`.",
        "",
        *table,
        "",
        "Answers that were not in the top 3:",
        "",
        *details,
        "",
        "This is a small test on short, invented documents. It helps to compare settings, but real "
        "documents may give different results.",
        "",
    ])  # fmt: skip
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
