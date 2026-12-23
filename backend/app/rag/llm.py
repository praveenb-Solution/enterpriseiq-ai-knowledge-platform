"""Talks to a language model.

The rest of the program knows only LanguageModel. To use another provider, write one more
class with the same method and return it from get_language_model.
"""

from functools import lru_cache
from typing import Annotated, Any, Protocol

import httpx2
from fastapi import Depends

from app.core.config import settings


class LanguageModelUnavailable(Exception):
    """The model could not reply. The message is safe to show to people."""


class LanguageModel(Protocol):
    name: str

    def complete(self, instructions: str, message: str, schema: dict[str, Any]) -> str:
        """Returns JSON text that should follow the schema."""


class Ollama:
    def __init__(self, url: str, name: str, transport: httpx2.BaseTransport | None = None):
        self.name = name
        # trust_env=False: a proxy setting on this computer must never receive the passages.
        self._client = httpx2.Client(
            base_url=url,
            timeout=httpx2.Timeout(180, connect=5),
            trust_env=False,
            transport=transport,
        )

    def complete(self, instructions: str, message: str, schema: dict[str, Any]) -> str:
        body = {
            "model": self.name,
            "messages": [
                {"role": "system", "content": instructions},
                {"role": "user", "content": message},
            ],
            "format": schema,
            "stream": False,
            "keep_alive": "10m",
            # Temperature 0 gives the most predictable answers. num_ctx leaves room for passages.
            "options": {"temperature": 0, "seed": 0, "num_ctx": 8192, "num_predict": 800},
        }
        try:
            reply = self._client.post("/api/chat", json=body)
        except httpx2.TimeoutException:
            raise LanguageModelUnavailable("The AI model took too long.") from None
        except httpx2.TransportError:
            raise LanguageModelUnavailable("The AI model is not running.") from None
        if reply.status_code == 404:
            raise LanguageModelUnavailable("The AI model is not installed.")
        if reply.status_code != 200:
            raise LanguageModelUnavailable("The AI model could not reply. Please try again.")
        return reply.json()["message"]["content"]


@lru_cache
def get_language_model() -> LanguageModel:
    return Ollama(settings.ollama_url, settings.chat_model)


ChatModel = Annotated[LanguageModel, Depends(get_language_model)]
