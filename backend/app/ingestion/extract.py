"""Takes the text out of PDF, Word and text files.

The type is decided by what is inside the file, not by its name, because anyone can
rename a file.
"""

import io
import re
import unicodedata
import zipfile
from dataclasses import dataclass

from docx import Document as WordDocument
from docx.table import Table
from pypdf import PdfReader

MAX_PAGES = 500
MAX_CHARACTERS = 2_000_000
MAX_UNPACKED_BYTES = 100 * 1024 * 1024

PDF = "application/pdf"
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
TXT = "text/plain"


class UnreadableDocument(Exception):
    """The message is safe to show to the person who uploaded the file."""


@dataclass
class Page:
    number: int | None  # Word and text files have no fixed pages
    text: str


def detect_type(data: bytes) -> str:
    if data.startswith(b"%PDF-"):
        return PDF
    if data.startswith(b"PK"):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                if "word/document.xml" in archive.namelist():
                    return DOCX
        except zipfile.BadZipFile:
            pass
    elif b"\x00" not in data:
        try:
            data.decode("utf-8")
            return TXT
        except UnicodeDecodeError:
            pass
    raise UnreadableDocument("Use a PDF, a Word file (.docx) or a plain text file (UTF-8).")


def extract(data: bytes) -> list[Page]:
    reader = {PDF: _read_pdf, DOCX: _read_docx, TXT: _read_txt}[detect_type(data)]
    try:
        pages = reader(data)
    except UnreadableDocument:
        raise
    except Exception as error:  # file libraries fail in many different ways
        raise UnreadableDocument("The file is damaged and could not be read.") from error
    pages = [Page(page.number, normalize(page.text)) for page in pages]
    pages = [page for page in pages if page.text]
    if not pages:
        raise UnreadableDocument("No text was found. Scanned pages are not supported yet.")
    if sum(len(page.text) for page in pages) > MAX_CHARACTERS:
        raise UnreadableDocument("The document has too much text. Please split it.")
    return pages


def _read_pdf(data: bytes) -> list[Page]:
    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted:
        raise UnreadableDocument("The PDF is password-protected. Remove the password first.")
    if len(reader.pages) > MAX_PAGES:
        raise UnreadableDocument(f"The PDF has more than {MAX_PAGES} pages. Please split it.")
    return [
        Page(number, _join_lines(page.extract_text() or ""))
        for number, page in enumerate(reader.pages, 1)
    ]


def _read_docx(data: bytes) -> list[Page]:
    # A .docx is a zip file. A tiny one can unpack to a huge size, so check first.
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(item.file_size for item in archive.infolist()) > MAX_UNPACKED_BYTES:
            raise UnreadableDocument("The Word file is too large when opened.")
    blocks = []
    for item in WordDocument(io.BytesIO(data)).iter_inner_content():
        if isinstance(item, Table):
            blocks += [" | ".join(cell.text for cell in row.cells) for row in item.rows]
        else:
            blocks.append(item.text)
    return [Page(None, "\n".join(blocks))]


def _read_txt(data: bytes) -> list[Page]:
    return [Page(None, data.decode("utf-8-sig"))]


def _join_lines(text: str) -> str:
    """PDFs break lines at the edge of the page. Put sentences back together."""
    return re.sub(r"(?<![.!?:])[ ]*\n(?=[a-z0-9])", " ", text)


def normalize(text: str) -> str:
    """Make text consistent: one kind of space, no invisible characters, tidy lines."""
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if c in "\n\t" or unicodedata.category(c)[0] != "C")
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
