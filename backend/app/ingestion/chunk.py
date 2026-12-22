"""Splits text into short passages ("chunks") that can be searched and cited.

Passages never cross a page, so each one has an exact page number. Neighbours share a
little text, so an idea that falls on a border is still whole in one of them.
"""

import re
from dataclasses import dataclass

from app.ingestion.extract import Page


@dataclass
class Chunk:
    position: int
    page_number: int | None
    content: str


def split_document(pages: list[Page], size: int, overlap: int) -> list[Chunk]:
    chunks: list[Chunk] = []
    for page in pages:
        for content in _split_page(page.text, size, overlap):
            chunks.append(Chunk(len(chunks), page.number, content))
    return chunks


def _split_page(text: str, size: int, overlap: int) -> list[str]:
    passages: list[str] = []
    current: list[str] = []
    for sentence in _sentences(text, size):
        if current and _length(current) + len(sentence) > size:
            passages.append("".join(current).strip())
            # Begin the next passage with the last sentences, if they fit.
            while current and (
                _length(current) > overlap or _length(current) + len(sentence) > size
            ):
                current.pop(0)
        current.append(sentence)
    if current:
        passages.append("".join(current).strip())
    return passages


def _sentences(text: str, size: int) -> list[str]:
    """Split after sentences and lines. A sentence longer than a passage is cut at spaces."""
    sentences = []
    for sentence in re.findall(r".+?(?:[.!?]+\s+|\n+|$)", text, flags=re.DOTALL):
        while len(sentence) > size:
            space = sentence.rfind(" ", 1, size)
            cut = space + 1 if space > 0 else size
            sentences.append(sentence[:cut])
            sentence = sentence[cut:]
        if sentence:
            sentences.append(sentence)
    return sentences


def _length(sentences: list[str]) -> int:
    return sum(len(sentence) for sentence in sentences)
