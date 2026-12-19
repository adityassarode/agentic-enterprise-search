from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document


def create_bm25_retriever(documents: list[Document]):
    retriever = BM25Retriever.from_documents(documents)
    retriever.k = 5

    return retriever