"""The API for the browser tests. Everything is real, except the AI models and the emails.

It uses its own empty database and folder, so your data is never touched. The browser tests
start and stop it by themselves: npm run test:browser
"""

import json
import os
import re
import tempfile
from pathlib import Path

from tests.database import environment, fresh_database

DATABASE = environment()["POSTGRES_DB"].removesuffix("_browser") + "_browser"
os.environ["POSTGRES_DB"] = DATABASE
os.environ["WEBSITE_URL"] = "http://localhost:5174"

import uvicorn  # noqa: E402

from app.core import mail  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.main import app  # noqa: E402
from app.rag import embeddings  # noqa: E402
from app.rag.llm import get_language_model  # noqa: E402
from tests.helpers import pretend_embed, reply  # noqa: E402

emails: list[dict[str, str]] = []


def words(text: str) -> set[str]:
    return set(re.findall(r"\w{4,}", text.lower()))


class ReadingModel:
    """A tiny stand-in: it copies the sentence that shares the most words with the question."""

    name = "stand-in"

    def complete(self, instructions, message, schema):
        data = json.loads(message)
        choices = [
            (len(words(sentence) & words(data["question"])), sentence, number)
            for number, passage in enumerate(data["passages"], 1)
            for sentence in re.split(r"(?<=[.!?])\s+|\n", passage["text"])
        ]
        shared, sentence, number = max(choices)
        return reply((sentence, [number])) if shared >= 2 else reply(found=False)


@app.get("/api/test/emails")
def read_emails() -> list[dict[str, str]]:
    return emails


if __name__ == "__main__":
    fresh_database(DATABASE)
    embeddings.embed = pretend_embed
    app.dependency_overrides[get_language_model] = ReadingModel
    mail.send = lambda to, subject, text: emails.append({"to": to, "text": text})
    with tempfile.TemporaryDirectory() as folder:
        settings.storage_folder = Path(folder)
        uvicorn.run(app, host="127.0.0.1", port=8001, log_level="warning")
