import io
import zipfile

import pytest
from pypdf import PdfReader, PdfWriter

from app.ingestion import extract as extraction
from app.ingestion.chunk import split_document
from app.ingestion.extract import DOCX, PDF, TXT, Page, UnreadableDocument, detect_type, extract
from scripts.make_samples import make_all


@pytest.fixture(scope="module")
def samples(tmp_path_factory):
    folder = tmp_path_factory.mktemp("samples")
    make_all(folder)
    return {path.suffix: path.read_bytes() for path in folder.iterdir()}


@pytest.mark.parametrize("suffix, kind", [(".pdf", PDF), (".docx", DOCX), (".txt", TXT)])
def test_file_type_comes_from_the_content(samples, suffix, kind):
    assert detect_type(samples[suffix]) == kind


def test_pdf_keeps_page_numbers_and_whole_sentences(samples):
    first, second = extract(samples[".pdf"])
    assert (first.number, second.number) == (1, 2)
    assert "In New York and San Francisco the hotel limit is 320 dollars per night." in first.text
    assert "The daily meal allowance is 65 dollars." in second.text


def test_word_file_includes_tables_in_order(samples):
    text = extract(samples[".docx"])[0].text
    assert "New vendor | 10 business days" in text
    assert text.index("Passwords") < text.index("Review times") < text.index("New vendor")


def test_text_file_with_accents():
    assert extract("Café opens at 8.".encode())[0].text == "Café opens at 8."


def test_text_is_tidied():
    messy = "\ufeffThe\u00a0\u00a0of\ufb01ce \u200bis   open.\r\n\r\n\r\n\r\nBring  ID."
    assert extraction.normalize(messy) == "The office is open.\n\nBring ID."


def make_zip(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return buffer.getvalue()


def locked_pdf(data):
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(data)))
    writer.encrypt("secret", algorithm="RC4-128")
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def blank_pdf():
    writer = PdfWriter()
    writer.add_blank_page(200, 200)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


@pytest.mark.parametrize(
    "make, message",
    [
        (lambda s: b"", "No text was found"),
        (lambda s: b"   \n ", "No text was found"),
        (lambda s: blank_pdf(), "No text was found"),
        (lambda s: b"\x89PNG\r\n\x1a\n\x00\x00", "Use a PDF"),
        (lambda s: make_zip({"photo.jpg": b"x"}), "Use a PDF"),
        (lambda s: b"%PDF-1.7 broken", "damaged"),
        (lambda s: make_zip({"word/document.xml": b"<broken"}), "damaged"),
        (lambda s: locked_pdf(s[".pdf"]), "password-protected"),
    ],
)
def test_bad_files_give_a_clear_message(samples, make, message):
    with pytest.raises(UnreadableDocument, match=message):
        extract(make(samples))


def test_word_file_that_unpacks_to_a_huge_size_is_refused(monkeypatch):
    monkeypatch.setattr(extraction, "MAX_UNPACKED_BYTES", 1000)
    with pytest.raises(UnreadableDocument, match="too large"):
        extract(make_zip({"word/document.xml": b"0" * 5000}))


def test_chunks_are_short_ordered_and_lose_nothing():
    sentences = [f"Rule number {n} is about topic {n}." for n in range(100)]
    pages = [Page(1, " ".join(sentences[:60])), Page(2, " ".join(sentences[60:]))]
    chunks = split_document(pages, size=300, overlap=80)
    assert [c.position for c in chunks] == list(range(len(chunks)))
    assert all(len(c.content) <= 300 for c in chunks)
    for number, sentence in enumerate(sentences):
        page = 1 if number < 60 else 2
        assert any(sentence in c.content and c.page_number == page for c in chunks)


def test_neighbouring_chunks_share_text():
    text = " ".join(f"Rule number {n} is about topic {n}." for n in range(30))
    first, second, *_ = split_document([Page(None, text)], size=300, overlap=80)
    assert second.content.split(". ")[0] in first.content


def test_very_long_sentence_is_cut_at_spaces():
    text = "word " * 500
    chunks = split_document([Page(None, text.strip())], size=200, overlap=50)
    assert all(len(c.content) <= 200 for c in chunks)
    assert {w for c in chunks for w in c.content.split()} == {"word"}
    assert split_document([Page(None, "x" * 1000)], size=200, overlap=50)
