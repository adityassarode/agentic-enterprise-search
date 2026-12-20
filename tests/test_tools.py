import asyncio
import pytest

from unittest.mock import AsyncMock
from importlib import import_module

from langchain_core.documents import Document

from agentic_enterprise_search.config import (
    MAX_INTERNAL_QUERIES,
    MAX_WEB_QUERIES
)


tools = import_module(
    "agentic_enterprise_search.agent.tools"
)


def make_result(query):
    return {
        "query": query,
        "results": [
            {
                "content": f"Evidence for {query}",
                "source": "https://example.com"
            }
        ]
    }


@pytest.fixture(autouse=True)
def mock_budget(monkeypatch):
    monkeypatch.setattr(
        tools,
        "budget_evidence",
        lambda results: results
    )


def test_unique_queries():
    queries = [
        "Remote work",
        "remote work",
        "  Remote   work  ",
        "Paid leave",
        ""
    ]

    results = tools.unique_queries(queries)

    assert len(results) == 2


def test_empty_queries():
    assert tools.unique_queries([]) == []


@pytest.mark.asyncio
async def test_internal_search(monkeypatch):
    documents = [
        Document(
            page_content="Remote working policy",
            metadata={"source": "remote.md"}
        )
    ]

    monkeypatch.setattr(
        tools,
        "hybrid_search",
        AsyncMock(return_value=documents)
    )

    monkeypatch.setattr(
        tools,
        "rerank_documents",
        lambda *args, **kwargs: documents
    )

    result = await tools.internal_search("remote work")

    assert result["query"] == "remote work"
    assert len(result["results"]) == 1
    assert result["results"][0]["source"] == "remote.md"


@pytest.mark.asyncio
async def test_web_search(monkeypatch):
    response = {
        "results": [
            {
                "title": "Google policy",
                "content": "Employee benefits",
                "url": "https://example.com/google"
            }
        ]
    }

    mock = AsyncMock()
    mock.ainvoke.return_value = response

    monkeypatch.setattr(
        tools,
        "search_tool",
        mock
    )

    result = await tools.web_search("Google benefits")

    assert len(result["results"]) == 1

    assert result["results"][0]["source"] == (
        "https://example.com/google"
    )

    mock.ainvoke.assert_awaited_once_with({
        "query": "Google benefits"
    })


@pytest.mark.asyncio
async def test_parallel_search(monkeypatch):
    internal_started = asyncio.Event()
    web_started = asyncio.Event()

    async def internal_search(query):
        internal_started.set()
        await web_started.wait()
        return make_result(query)

    async def web_search(query):
        web_started.set()
        await internal_started.wait()
        return make_result(query)

    monkeypatch.setattr(
        tools,
        "internal_search",
        internal_search
    )

    monkeypatch.setattr(
        tools,
        "web_search",
        web_search
    )

    results = await asyncio.wait_for(
        tools.execute_searches(
            ["remote work"],
            ["Google remote work"]
        ),
        timeout=2
    )

    assert len(results["internal"]) == 1
    assert len(results["web"]) == 1


@pytest.mark.asyncio
async def test_partial_failure(monkeypatch):
    monkeypatch.setattr(
        tools,
        "internal_search",
        AsyncMock(side_effect=RuntimeError("Internal API failed"))
    )

    monkeypatch.setattr(
        tools,
        "web_search",
        AsyncMock(return_value=make_result("Google"))
    )

    results = await tools.execute_searches(
        ["company policy"],
        ["Google"]
    )

    assert "error" in results["internal"][0]
    assert results["internal"][0]["results"] == []
    assert len(results["web"][0]["results"]) == 1


@pytest.mark.asyncio
async def test_concurrency_limit(monkeypatch):
    active = 0
    peak = 0

    async def search(query):
        nonlocal active, peak

        active += 1
        peak = max(peak, active)

        try:
            await asyncio.sleep(0.01)
            return make_result(query)
        finally:
            active -= 1

    monkeypatch.setattr(tools, "internal_search", search)
    monkeypatch.setattr(tools, "web_search", search)

    await tools.execute_searches(
        ["a", "b", "c", "d"],
        ["e", "f", "g", "h"]
    )

    assert 1 < peak <= 3


def test_query_limits(monkeypatch):
    mock = AsyncMock(
        return_value={"internal": [], "web": []}
    )

    monkeypatch.setattr(
        tools,
        "execute_searches",
        mock
    )

    tools.search_knowledge.invoke({
        "internal_queries": [
            f"internal {i}" for i in range(10)
        ],
        "web_queries": [
            f"web {i}" for i in range(10)
        ]
    })

    internal, web = mock.call_args.args

    assert len(internal) == MAX_INTERNAL_QUERIES
    assert len(web) == MAX_WEB_QUERIES


def test_duplicate_query_prevention(monkeypatch):
    mock = AsyncMock(
        return_value={"internal": [], "web": []}
    )

    monkeypatch.setattr(
        tools,
        "execute_searches",
        mock
    )

    tools.search_knowledge.invoke({
        "internal_queries": [
            "remote work",
            "REMOTE WORK",
            " remote   work "
        ],
        "web_queries": []
    })

    internal, web = mock.call_args.args

    assert len(internal) == 1
    assert web == []


def test_no_search_queries():
    result = tools.search_knowledge.invoke({
        "internal_queries": [],
        "web_queries": []
    })

    assert result == {
        "internal": [],
        "web": []
    }