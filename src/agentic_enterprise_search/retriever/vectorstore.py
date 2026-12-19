from langchain_chroma import Chroma
from .embeddings import embeddings
from langchain_core.documents import Document
import hashlib

vectorstore = Chroma(
        collection_name="enterprise_docs",
        embedding_function=embeddings,
        persist_directory="./data/chroma",
    )

def add_documents_to_vectorstore(documents: list[Document]) -> list[str]:
    """Adds documents to the vectorstore and returns their IDs."""
    ids = [
        hashlib.sha256(
            (doc.metadata.get("source", "") + doc.page_content).encode()
        ).hexdigest()
        for doc in documents
    ]
    return vectorstore.add_documents(documents, ids=ids)
