from typing import Literal
from langchain_core.messages import ToolMessage

from agentic_enterprise_search.agent.state import AgentState
from agentic_enterprise_search.agent.nodes import get_current_turn
from langgraph.graph import END



def agent_router(state: AgentState):

    messages = state["messages"]
    last_message = messages[-1]

    if last_message.tool_calls:
        return "tools"

    current_turn = get_current_turn(messages)

    search_used = any(
        isinstance(message, ToolMessage)
        for message in current_turn
    )

    if search_used:
        return "verify_answer"

    return END