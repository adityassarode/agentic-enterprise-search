import asyncio
import pytest

from unittest.mock import AsyncMock
from langchain_core.documents import Document

from agentic_enterprise_search.retriever import hybrid


@pytest.fixture
def documents():
    return [
        Document(
            page_content="Employees can work remotely.",
            metadata={"source": "remote-work.md"}
        ),
        Document(
            page_content="Employees receive paid leave.",
            metadata={"source": "leave.md"}
        )
    ]


@pytest.mark.asyncio
async def test_similarity_search(monkeypatch, documents):
    mock = AsyncMock(return_value=documents)

    monkeypatch.setattr(
        hybrid.vectorstore,
        "asimilarity_search",
        mock
    )

    results = await hybrid.similarity_search("remote work")

    assert results == documents
    mock.assert_awaited_once_with("remote work", k=5)


@pytest.mark.asyncio
async def test_bm25_search(monkeypatch, documents):
    mock = AsyncMock()
    mock.ainvoke.return_value = documents

    monkeypatch.setattr(
        hybrid,
        "bm25_retriever",
        mock
    )

    results = await hybrid.bm25_similarity_search("leave")

    assert results == documents

    mock.ainvoke.assert_awaited_once_with("leave")


@pytest.mark.asyncio
async def test_hybrid_search(monkeypatch, documents):
    monkeypatch.setattr(
        hybrid,
        "similarity_search",
        AsyncMock(return_value=[documents[0]])
    )

    monkeypatch.setattr(
        hybrid,
        "bm25_similarity_search",
        AsyncMock(return_value=[documents[1]])
    )

    results = await hybrid.hybrid_search("company policy")

    assert len(results) == 2
    assert all(isinstance(doc, Document) for doc in results)


@pytest.mark.asyncio
async def test_duplicate_documents(monkeypatch, documents):
    monkeypatch.setattr(
        hybrid,
        "similarity_search",
        AsyncMock(return_value=documents)
    )

    monkeypatch.setattr(
        hybrid,
        "bm25_similarity_search",
        AsyncMock(return_value=documents)
    )

    results = await hybrid.hybrid_search("policy")

    assert len(results) == 2


@pytest.mark.asyncio
async def test_empty_results(monkeypatch):
    monkeypatch.setattr(
        hybrid,
        "similarity_search",
        AsyncMock(return_value=[])
    )

    monkeypatch.setattr(
        hybrid,
        "bm25_similarity_search",
        AsyncMock(return_value=[])
    )

    assert await hybrid.hybrid_search("unknown") == []


@pytest.mark.asyncio
async def test_parallel_retrieval(monkeypatch):
    vector_started = asyncio.Event()
    bm25_started = asyncio.Event()

    async def vector_search(query):
        vector_started.set()
        await bm25_started.wait()
        return []

    async def bm25_search(query):
        bm25_started.set()
        await vector_started.wait()
        return []

    monkeypatch.setattr(
        hybrid,
        "similarity_search",
        vector_search
    )

    monkeypatch.setattr(
        hybrid,
        "bm25_similarity_search",
        bm25_search
    )

    await asyncio.wait_for(
        hybrid.hybrid_search("policy"),
        timeout=2
    )

    assert vector_started.is_set()
    assert bm25_started.is_set()


@pytest.mark.asyncio
async def test_retrieval_failure(monkeypatch):
    monkeypatch.setattr(
        hybrid,
        "similarity_search",
        AsyncMock(side_effect=RuntimeError("API failed"))
    )

    monkeypatch.setattr(
        hybrid,
        "bm25_similarity_search",
        AsyncMock(return_value=[])
    )

    with pytest.raises(RuntimeError):
        await hybrid.hybrid_search("policy")