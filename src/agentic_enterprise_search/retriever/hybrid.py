from .vectorstore import vectorstore
from .bm25 import create_bm25_retriever
from ..ingestion.splitter import split_documents

chunks = split_documents()
bm25_retriever = create_bm25_retriever(chunks)

def similarity_search(query: str):
    """Performs a similarity search in the vectorstore for the given query."""
    return vectorstore.similarity_search(query,k=5)

def  bm25_similarity_search(query: str):
   
    """Performs a BM25 similarity search in the vectorstore for the given query."""
    
    return bm25_retriever.invoke(query)

def hybrid_search(query: str):
    """Performs a hybrid search using both vectorstore and BM25 retrievers."""
    vectorstore_results = similarity_search(query)
    bm25_results = bm25_similarity_search(query)

    # Combine results from both methods
    combined_results = vectorstore_results + bm25_results

    return combined_results