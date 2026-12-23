"""Turns text into a vector: 384 numbers that describe its meaning.

Texts with a similar meaning get similar vectors, even when they share no words.
The model runs on this computer, so no text is sent anywhere.
"""

import os
from functools import lru_cache
from pathlib import Path
from threading import Lock

from app.core.config import settings
from app.models.documents import EMBEDDING_SIZE

_one_at_a_time = Lock()


class ModelUnavailable(Exception):
    """The model was not downloaded, or does not fit the database."""


def searchable_text(filename: str, content: str) -> str:
    """Adds the document title, so a passage keeps its subject. See decision 8."""
    title = Path(filename).stem.replace("-", " ").replace("_", " ").capitalize()
    return f"{title[:100]}\n{content}"


def embed(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    with _one_at_a_time:
        return _load_model().encode(texts, normalize_embeddings=True).tolist()


@lru_cache
def _load_model():
    # Without this, a library contacts huggingface.co each time the model is loaded.
    os.environ["HF_HUB_OFFLINE"] = "1"
    # Imported here because it takes seconds, and most of the program never needs it.
    from sentence_transformers import SentenceTransformer

    try:
        model = SentenceTransformer(
            settings.embedding_model,
            cache_folder=str(settings.models_folder),
            device="cpu",  # fast enough, and leaves the graphics chip free for the chat model
            local_files_only=True,  # never go online while the program is running
        )
    except (OSError, ValueError) as error:
        raise ModelUnavailable("The search model is not installed.") from error
    if model.get_embedding_dimension() != EMBEDDING_SIZE:
        raise ModelUnavailable("The search model does not fit the database.")
    return model
