from langchain_chroma import Chroma
from .embeddings import embeddings
from langchain_core.documents import Document
import hashlib

vectorstore = Chroma(
        collection_name="enterprise_docs",
        embedding_function=embeddings,
        persist_directory="./data/chroma",
    )

def add_documents_to_vectorstore(
    documents: list[Document],
    batch_size: int = 64
) -> list[str]:

    unique_documents = {}

    for doc in documents:
        doc_id = hashlib.sha256(
            (
                doc.metadata.get("source", "")
                + doc.page_content
            ).encode("utf-8")
        ).hexdigest()

        unique_documents[doc_id] = doc

    existing_ids = set(vectorstore.get(include=[])["ids"])

    pending = [
        (doc_id, doc)
        for doc_id, doc in unique_documents.items()
        if doc_id not in existing_ids
    ]

    print(f"Total chunks: {len(documents)}")
    print(f"Unique chunks: {len(unique_documents)}")
    print(f"Already indexed: {len(unique_documents) - len(pending)}")
    print(f"Pending chunks: {len(pending)}")

    indexed_ids = []

    for i in range(0, len(pending), batch_size):
        batch = pending[i:i + batch_size]

        ids = vectorstore.add_documents(
            [doc for _, doc in batch],
            ids=[doc_id for doc_id, _ in batch]
        )

        indexed_ids.extend(ids)

        print(
            f"Progress: {len(indexed_ids)}/{len(pending)} "
            "chunks indexed",
            flush=True
        )

    return indexed_ids
