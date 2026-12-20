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
    start = perf_counter()

    documents = await hybrid_search(query)

    print(
        f"[Internal] {query} | "
        f"Retrieved: {len(documents)} | "
        f"Time: {perf_counter() - start:.2f}s"
    )

    rerank_start = perf_counter()

    ranked_documents = await asyncio.to_thread(
        rerank_documents,
        query,
        documents,
        top_k=RERANK_TOP_K
    )

    print(
        f"[Reranker] {query} | "
        f"Selected: {len(ranked_documents)} | "
        f"Time: {perf_counter() - rerank_start:.2f}s"
    )

    for doc in ranked_documents:
        print(
            f"  Source: {doc.metadata.get('source', '')}"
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
    start = perf_counter()

    response = await search_tool.ainvoke({
        "query": query
    })

    results = response.get("results", [])

    print(
        f"[Web] {query} | "
        f"Results: {len(results)} | "
        f"Time: {perf_counter() - start:.2f}s"
    )

    for result in results:
        print(f"  Source: {result.get('url', '')}")

    return {
        "query": query,
        "results": [
            {
                "content": result.get("content", ""),
                "source": result.get("url", ""),
                "title": result.get("title", "")
            }
            for result in results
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

def log_evidence(results: dict, stage: str):
    print(f"\n--- Evidence {stage} ---")

    for source in ("internal", "web"):
        for group in results.get(source, []):
            print(
                f"{source}: {group['query']} | "
                f"Documents: {len(group['results'])}"
            )

            if "error" in group:
                print(f"Error: {group['error']}")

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
        execute_searches(internal_queries, web_queries)
    )

    print(f"Search execution: {perf_counter() - start:.2f}s")

    log_evidence(results, "BEFORE BUDGET")

    budget_start = perf_counter()

    results = budget_evidence(results)

    print(
        f"Evidence budgeting: "
        f"{perf_counter() - budget_start:.2f}s"
    )

    log_evidence(results, "AFTER BUDGET")

    print(f"Total search: {perf_counter() - start:.2f}s")

    return results


tools = [search_knowledge]