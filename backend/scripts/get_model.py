"""Downloads the search model once, then checks that it understands meaning.

Run it from the backend folder: python -m scripts.get_model
"""

from sentence_transformers import SentenceTransformer

from app.core.config import settings
from app.rag.embeddings import embed

QUESTION = "How much holiday do I get?"
PASSAGES = [
    "Full-time employees receive 20 vacation days each year.",
    "Report a lost or stolen laptop to the security team within one hour.",
    "The daily meal allowance is 65 dollars.",
]

if __name__ == "__main__":
    SentenceTransformer(
        settings.embedding_model, cache_folder=str(settings.models_folder), device="cpu"
    )
    question, *passages = embed([QUESTION, *PASSAGES])
    print(f"\nModel ready: {settings.embedding_model}, {len(question)} numbers for each text")
    print(f"Question: {QUESTION}")
    for text, vector in zip(PASSAGES, passages, strict=True):
        similarity = sum(a * b for a, b in zip(question, vector, strict=True))
        print(f"  {similarity:.2f}  {text}")
