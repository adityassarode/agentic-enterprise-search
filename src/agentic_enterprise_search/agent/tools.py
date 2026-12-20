import asyncio
from langchain_core.tools import tool
from langchain_tavily import TavilySearch

from agentic_enterprise_search.retriever.hybrid import hybrid_search
from agentic_enterprise_search.retriever.reranker import rerank_documents

from agentic_enterprise_search.config import (
    MAX_INTERNAL_QUERIES,
    MAX_WEB_QUERIES,
    RERANK_TOP_K
)

from time import perf_counter

from agentic_enterprise_search.agent.context import (
    budget_evidence
)

search_tool = TavilySearch(
    max_results=3,
    search_depth="basic"
)


def unique_queries(queries: list[str]) -> list[str]:
    unique = {}

    for query in queries:
        normalized = " ".join(query.lower().split())

        if normalized:
            unique.setdefault(normalized, query)

    return list(unique.values())


async def internal_search(query: str):
    documents = await hybrid_search(query)

    ranked_documents = await asyncio.to_thread(
        rerank_documents,
        query,
        documents,
        ttop_k=RERANK_TOP_K
    )

    return {
        "query": query,
        "results": [
            {
                "content": doc.page_content,
                "source": doc.metadata.get("source", "")
            }
            for doc in ranked_documents
        ]
    }


async def web_search(query: str):
    response = await search_tool.ainvoke({
        "query": query
    })

    return {
        "query": query,
        "results": [
            {
                "content": result.get("content", ""),
                "source": result.get("url", ""),
                "title": result.get("title", "")
            }
            for result in response.get("results", [])
        ]
    }


async def execute_searches(
    internal_queries: list[str],
    web_queries: list[str]
):
    semaphore = asyncio.Semaphore(3)

    async def execute(search_function, query):
        async with semaphore:
            try:
                return await search_function(query)
            except Exception as error:
                return {
                    "query": query,
                    "error": str(error),
                    "results": []
                }

    internal_tasks = [
        execute(internal_search, query)
        for query in internal_queries
    ]

    web_tasks = [
        execute(web_search, query)
        for query in web_queries
    ]

    internal_results, web_results = await asyncio.gather(
        asyncio.gather(*internal_tasks),
        asyncio.gather(*web_tasks)
    )

    return {
        "internal": internal_results,
        "web": web_results
    }


@tool
def search_knowledge(
    internal_queries: list[str],
    web_queries: list[str]
) -> dict:
    """Search internal company documents and public web sources.

    Submit all independent queries together.
    Use an empty list when a source is unnecessary.
    Never include confidential information in web queries.
    """

    internal_queries = unique_queries(
        internal_queries
    )[:MAX_INTERNAL_QUERIES]

    web_queries = unique_queries(
        web_queries
    )[:MAX_WEB_QUERIES]

    start = perf_counter()

    results = asyncio.run(
        execute_searches(
            internal_queries,
            web_queries
        )
    )

    results = budget_evidence(results)

    print(f"Search: {perf_counter() - start:.2f}s")

    return results


tools = [search_knowledge]