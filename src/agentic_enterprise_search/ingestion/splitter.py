from .loader import load_documents
from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_documents():
    """Loads documents and splits them into smaller chunks."""
    docs = load_documents()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(docs)

    return chunks   