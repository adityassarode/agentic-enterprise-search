from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from agentic_enterprise_search.memory.checkpoint import checkpointer
from agentic_enterprise_search.agent.nodes import agent_node,verify_answer
from agentic_enterprise_search.agent.edges import agent_router
from agentic_enterprise_search.agent.state import AgentState
from agentic_enterprise_search.agent.tools import tools

tools_node = ToolNode(tools, handle_tool_errors=True)

graph = StateGraph(AgentState)

graph.add_node("agent", agent_node)
graph.add_node("tools",tools_node)
graph.add_node("verify_answer", verify_answer)


graph.add_edge(START, "agent")
graph.add_conditional_edges("agent",agent_router)
graph.add_edge("tools", "agent")
graph.add_edge("verify_answer", END)

workflow = graph.compile(checkpointer=checkpointer)