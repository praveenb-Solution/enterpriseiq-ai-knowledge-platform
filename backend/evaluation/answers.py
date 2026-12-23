"""Asks a language model every test question and checks what it says.

Run it from the backend folder, with one or more model names to compare:
python -m evaluation.answers granite4.1:8b
"""

import re
import sys
import uuid
from dataclasses import dataclass
from statistics import median
from time import perf_counter

from app.core.config import PROJECT_ROOT, settings
from app.rag.answer import Answer, write_answer
from app.rag.llm import LanguageModel, LanguageModelUnavailable, Ollama
from app.rag.search import FoundPassage
from evaluation.retrieval import (
    QUESTIONS,
    Passage,
    is_right,
    make_passages,
    rank_all,
    read_samples,
)

REPORT = PROJECT_ROOT / "docs" / "evaluation" / "answer-results.md"


@dataclass
class Checked:
    question: str
    verdict: str
    text: str
    seconds: float


def judge(question: dict, answer: Answer) -> str:
    """Decides whether an answer is right. A person should still read the answers."""
    if "answer" not in question:
        return "rightly refused" if answer.text is None else "invented"
    if answer.text is None:
        return "wrongly refused"
    if not re.search(rf"\b(?:{question['fact']})\b", answer.text, flags=re.IGNORECASE):
        return "wrong"
    cited = [Passage(source.filename, source.content) for source in answer.sources]
    return "correct" if any(is_right(p, question) for p in cited) else "wrong source"


def ask_all(model: LanguageModel, best_passages: list[list[FoundPassage]]) -> list[Checked]:
    write_answer("Hello?", best_passages[0], model)  # loads the model, so it is not timed
    results = []
    for number, (question, passages) in enumerate(zip(QUESTIONS, best_passages, strict=True), 1):
        start = perf_counter()
        try:
            answer = write_answer(question["question"], passages, model)
            verdict, text = judge(question, answer), answer.text or "(not enough information)"
        except LanguageModelUnavailable as problem:
            verdict, text = "no reply", str(problem)
        results.append(Checked(question["question"], verdict, text, perf_counter() - start))
        print(f"{model.name}  {number}/{len(QUESTIONS)}  {verdict}", file=sys.stderr)
    return results


def summary(model: str, results: list[Checked]) -> dict[str, str]:
    verdicts = [result.verdict for result in results]
    unknown = sum("answer" not in question for question in QUESTIONS)
    known = len(QUESTIONS) - unknown
    seconds = [result.seconds for result in results]
    correct, refused = verdicts.count("correct"), verdicts.count("rightly refused")
    return {
        "Model": f"`{model}`",
        "Correct": f"{correct}/{known} ({correct / known:.0%})",
        "Wrong or wrong source": str(verdicts.count("wrong") + verdicts.count("wrong source")),
        "Wrongly refused": str(verdicts.count("wrongly refused")),
        "No answer exists: refused": f"{refused}/{unknown} ({refused / unknown:.0%})",
        "No reply": str(verdicts.count("no reply")),
        "Seconds (middle / slowest)": f"{median(seconds):.1f} / {max(seconds):.1f}",
    }


def main(names: list[str]) -> None:
    passages = make_passages(read_samples(), settings.chunk_size, settings.chunk_overlap)
    best = [
        [
            FoundPassage(uuid.uuid4(), p.file, None, p.content, score)
            for score, p in ranked[: settings.answer_passages]
        ]
        for ranked in rank_all(passages, with_title=True)
    ]
    rows, details = [], []
    for name in names:
        try:
            results = ask_all(Ollama(settings.ollama_url, name), best)
        except LanguageModelUnavailable as problem:
            raise SystemExit(f"{name}: {problem}") from None
        rows.append(summary(name, results))
        details += ["", f"## Every answer from `{name}`", ""]
        details += [f"- **{r.verdict}**: {r.question} → {r.text}" for r in results]

    lines = [
        "# How good are the answers?",
        "",
        f"Each question was answered from the best {settings.answer_passages} passages of the "
        "invented sample documents. Created by `python -m evaluation.answers`.",
        "",
        "| " + " | ".join(rows[0]) + " |",
        "| " + " | ".join("---" for _ in rows[0]) + " |",
        *("| " + " | ".join(row.values()) + " |" for row in rows),
        "",
        "Correct means: the answer states the key fact, and one of its sources holds that fact. "
        "The check looks for key words, so it can miss a mistake elsewhere in the sentence. "
        "Times were measured on one computer, one question at a time, and leave out the search.",
        "",
        "This is a small test on short, invented documents. Real documents may give other results.",
        *details,
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n" + "\n".join(lines[4 : 6 + len(rows)]))
    print("\nNot right:")
    for line in details:
        if line.startswith("## ") or not line.startswith(("- **correct", "- **rightly")):
            print(line)
    print(f"\nEvery answer was saved in {REPORT.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:] or [settings.chat_model])
