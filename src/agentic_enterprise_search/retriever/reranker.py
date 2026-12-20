from threading import Lock

from sentence_transformers import CrossEncoder
from langchain_core.documents import Document

from agentic_enterprise_search.config import RERANK_TOP_K


model = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2",
    device="cpu"
)

model_lock = Lock()


def rerank_documents(
    query: str,
    documents: list[Document],
    top_k: int = RERANK_TOP_K
) -> list[Document]:

    if not documents or top_k <= 0:
        return []

    pairs = [
        (query, doc.page_content)
        for doc in documents
    ]

    with model_lock:
        scores = model.predict(
            pairs,
            batch_size=16,
            show_progress_bar=False
        )

    ranked = sorted(
        zip(documents, scores),
        key=lambda item: item[1],
        reverse=True
    )

    return [
        doc for doc, score in ranked[:top_k]
    ]