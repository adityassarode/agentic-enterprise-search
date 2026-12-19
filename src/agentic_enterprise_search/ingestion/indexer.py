from .splitter import split_documents
from ..retriever.vectorstore import add_documents_to_vectorstore


def index_documents():
    chunks = split_documents()

    print(f"Total chunks: {len(chunks)}")

    ids = add_documents_to_vectorstore(chunks)

    print(f"Newly indexed chunks: {len(ids)}")


if __name__ == "__main__":
    index_documents()