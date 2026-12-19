

from agentic_enterprise_search.agent.state import AgentState


def search_router(
    state: AgentState,
):

    if state["route"] == "retrieve":
        return "retrieve_documents"

    elif state["route"] == "web_search":
        return "web_search"

    return "direct_answer"

def relevance_router(
    state: AgentState,
):

    if state["sufficient_information"]:
        return "generate_answer"

    if state["retrieval_retries"] >= 2:
        return "insufficient_information"

    return "rewrite_query"


def answer_supported_router(
    state: AgentState,
):

    if state["supported"]:
        return "answer_with_citations"

    if state["correction_retries"] >= 2:
        return "unable_to_verify"

    return "correct_answer"

