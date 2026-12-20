from .vectorstore import vectorstore
from .bm25 import create_bm25_retriever
from ..ingestion.splitter import split_documents

import asyncio


chunks = split_documents()
bm25_retriever = create_bm25_retriever(chunks)


async def similarity_search(query: str):
    return await vectorstore.asimilarity_search(
        query,
        k=5
    )


async def bm25_similarity_search(query: str):
    return await bm25_retriever.ainvoke(query)


async def hybrid_search(query: str):

    vector_results, bm25_results = await asyncio.gather(
        similarity_search(query),
        bm25_similarity_search(query)
    )

    unique = {}

    for doc in vector_results + bm25_results:

        key = (
            doc.metadata.get("source", ""),
            doc.page_content
        )

        unique.setdefault(key, doc)

    return list(unique.values())