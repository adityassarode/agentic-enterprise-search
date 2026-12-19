
from langchain_core.tools import tool
from agentic_enterprise_search.retriever.hybrid import hybrid_search
from agentic_enterprise_search.retriever.reranker import rerank_documents
from langchain_tavily import TavilySearch

search_tool = TavilySearch(max_results=5, search_depth="advanced")

@tool
def search_documents(query: str):
    """
    Search the internal knowledge base for relevant information.

    Combines semantic vector search and BM25 keyword search,
    followed by cross-encoder reranking to retrieve the five
    most relevant documents.

    Use this tool for questions about company policies,
    procedures, technical documentation, and internal knowledge.

    Args:
        query: A clear and specific search query.

    Returns:
        Up to five relevant documents ranked by relevance,
        including their content and source metadata for citations.
    """
    results = hybrid_search(query)
    reranked_results = rerank_documents(query, results, top_k=5)
    return reranked_results





