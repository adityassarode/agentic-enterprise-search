import pytest
from langchain_core.documents import Document
from agentic_enterprise_search.retriever.vectorstore import add_documents_to_vectorstore
from agentic_enterprise_search.ingestion.splitter import split_documents
from agentic_enterprise_search.retriever.hybrid import (
    similarity_search,
    bm25_similarity_search,
    hybrid_search,
)
from agentic_enterprise_search.retriever.reranker import (
    rerank_documents,
)

chunks = split_documents()

add_documents_to_vectorstore(chunks)


QUERY = "What is GitLab's remote work policy?"


def print_results(name, results):
    print(f"\n{'=' * 70}")
    print(name)
    print(f"Total results: {len(results)}")
    print("=" * 70)

    for i, doc in enumerate(results, start=1):
        print(f"\nResult {i}")
        print(f"Source: {doc.metadata.get('source', 'Unknown')}")
        print(f"Content: {doc.page_content[:500]}")
        print("-" * 70)


@pytest.mark.slow
def test_similarity_search():
    results = similarity_search(QUERY)

    assert isinstance(results, list)
    assert len(results) > 0
    assert all(isinstance(doc, Document) for doc in results)

    print_results("SEMANTIC SEARCH", results)


@pytest.mark.slow
def test_bm25_search():
    results = bm25_similarity_search(QUERY)

    assert isinstance(results, list)
    assert len(results) > 0
    assert all(isinstance(doc, Document) for doc in results)

    print_results("BM25 SEARCH", results)


@pytest.mark.slow
def test_hybrid_search():
    results = hybrid_search(QUERY)

    assert isinstance(results, list)
    assert len(results) > 0
    assert all(isinstance(doc, Document) for doc in results)

    keys = [
        (doc.metadata.get("source"), doc.page_content)
        for doc in results
    ]

    assert len(keys) == len(set(keys)), "Duplicate documents found"

    print_results("HYBRID SEARCH", results)


@pytest.mark.slow
def test_reranker():
    documents = hybrid_search(QUERY)
    results = rerank_documents(QUERY, documents, top_k=5)

    assert 0 < len(results) <= 5
    assert all(isinstance(doc, Document) for doc in results)
    assert all(doc in documents for doc in results)

    print_results("RERANKED RESULTS", results)