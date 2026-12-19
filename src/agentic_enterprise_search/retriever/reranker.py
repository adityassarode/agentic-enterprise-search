from functools import lru_cache

from sentence_transformers import CrossEncoder
from langchain_core.documents import Document


@lru_cache(maxsize=1)
def get_model() -> CrossEncoder:
    return CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L-6-v2",
        device="cpu",
    )


def rerank_documents(
    query: str,
    documents: list[Document],
    top_k: int = 5,
) -> list[Document]:
    """Rank documents based on their relevance to the query."""

    if not documents or top_k <= 0:
        return []

    pairs = [
        (query, doc.page_content)
        for doc in documents
    ]

    scores = get_model().predict(pairs)

    ranked = sorted(
        zip(documents, scores),
        key=lambda item: item[1],
        reverse=True,
    )

    return [doc for doc, score in ranked[:top_k]]