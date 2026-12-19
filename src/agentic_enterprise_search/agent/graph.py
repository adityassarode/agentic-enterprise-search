from langgraph.graph import StateGraph,START,END
from agentic_enterprise_search.memory.checkpoint import checkpointer
from agentic_enterprise_search.agent.nodes import ( 
    check_retrieved_documents,
    genrate_answer,
    rewrite_quary,
    verify_answer,
    correct_answer,
    understand_query,
    direct_answer,
    retrieve_documents,
    web_search,
    insufficient_information,
    answer_with_citations,
    unable_to_verify,
    final_response)
from agentic_enterprise_search.agent.edges import (
    search_router,
    relevance_router,
    answer_supported_router
)
from agentic_enterprise_search.agent.state import AgentState
graph = StateGraph(AgentState)

graph.add_node("check_retrieved_documents",check_retrieved_documents)
graph.add_node("generate_answer",genrate_answer)
graph.add_node("rewrite_query",rewrite_quary)
graph.add_node("verify_answer",verify_answer)
graph.add_node("correct_answer",correct_answer)
graph.add_node("understand_query",understand_query)
graph.add_node("direct_answer",direct_answer)
graph.add_node("retrieve_documents",retrieve_documents)
graph.add_node("web_search",web_search)
graph.add_node("insufficient_information",insufficient_information)
graph.add_node("answer_with_citations",answer_with_citations)
graph.add_node("unable_to_verify",unable_to_verify)
graph.add_node("final_response",final_response)


graph.add_edge(START,"understand_query")
graph.add_conditional_edges("understand_query",search_router)
graph.add_edge("retrieve_documents","check_retrieved_documents")
graph.add_edge("web_search","check_retrieved_documents")
graph.add_edge("direct_answer","final_response")
graph.add_conditional_edges("check_retrieved_documents",relevance_router)
graph.add_conditional_edges("rewrite_query",search_router)
graph.add_edge("insufficient_information","final_response")
graph.add_edge("generate_answer","verify_answer")
graph.add_conditional_edges("verify_answer",answer_supported_router)
graph.add_edge("correct_answer","verify_answer")
graph.add_edge("answer_with_citations","final_response")
graph.add_edge("unable_to_verify","final_response")
graph.add_edge("final_response",END)






workflow = graph.compile(checkpointer=checkpointer)