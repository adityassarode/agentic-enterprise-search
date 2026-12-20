from agentic_enterprise_search.llm import llm
from agentic_enterprise_search.agent.state import AgentState,answer_verifier

from agentic_enterprise_search.agent.tools import tools
from agentic_enterprise_search.agent.prompts import  AGENT_PROMPT,VERIFY_ANSWER_PROMPT

from langchain_core.messages import  SystemMessage,HumanMessage,AIMessage,ToolMessage



llm_with_tools = llm.bind_tools(tools)


from time import perf_counter

from agentic_enterprise_search.agent.context import (
    get_current_turn,
    get_recent_history
)


def agent_node(state: AgentState):

    start = perf_counter()

    messages = state["messages"]

    history = get_recent_history(messages)
    current_turn = get_current_turn(messages)

    response = llm_with_tools.invoke([
        SystemMessage(content=AGENT_PROMPT),
        *history,
        *current_turn
    ])

    print(f"Agent: {perf_counter() - start:.2f}s")
    print(f"Tool calls: {response.tool_calls}")
    print(f"Tokens: {response.usage_metadata}")

    return {"messages": [response]}

def get_current_turn(messages):

    for i in range(len(messages) - 1, -1, -1):

        if isinstance(messages[i], HumanMessage):
            return messages[i:]

    return messages


def verify_answer(state: AgentState):

    messages = state["messages"]

    current_turn = get_current_turn(messages)

    question = current_turn[0].content
    draft = current_turn[-1]

    

    evidence = "\n\n".join(
        f"Tool: {message.name}\n"
        f"Result: {message.content}"
        for message in current_turn
        if isinstance(message, ToolMessage)
    )

    previous_context = "\n".join(
        f"{message.type}: {message.content}"
        for message in messages[:-len(current_turn)]
        if isinstance(message, (HumanMessage, AIMessage))
        and not getattr(message, "tool_calls", [])
    )
    start = perf_counter()
    result = answer_verifier.invoke([
        SystemMessage(content=VERIFY_ANSWER_PROMPT),
        HumanMessage(content=f"""
Conversation context:
{previous_context}

Question:
{question}

Retrieved evidence:
{evidence}

Generated answer:
{draft.content}
""")
    ])
    print("\n--- ORIGINAL ANSWER ---")
    print(draft.content)

    print("\n--- VERIFIED ANSWER ---")
    print(result.answer)

    print("\n--- UNSUPPORTED CLAIMS ---")
    print(result.unsupported_claims)

    print("\n--- ANSWER CHANGED ---")
    print(draft.content != result.answer)
    print(f"Verification: {perf_counter() - start:.2f}s")
    print(f"Supported: {result.supported}")
    print(f"Complete: {result.complete}")
    print(f"Unsupported: {result.unsupported_claims}")
    print(f"Missing: {result.missing_information}")

    if result.supported:
        answer = result.answer

    else:
        answer = (
            "I couldn't verify the answer "
            "using the available sources."
        )

    return {
        "messages": [
            AIMessage(
                id=draft.id,
                content=answer
            )
        ]
    }

def normalize_query(query: str) -> str:
    return " ".join(query.lower().strip().split())


def filter_queries(queries, searched_queries):
    seen = {
        normalize_query(query)
        for query in searched_queries
    }

    unique = []

    for query in queries:
        normalized = normalize_query(query)

        if normalized and normalized not in seen:
            unique.append(query)
            seen.add(normalized)

    return unique

def deduplicate_documents(documents):
    unique = {}

    for doc in documents:
        key = (
            doc.metadata.get("source", ""),
            doc.page_content
        )

        unique.setdefault(key, doc)

    return list(unique.values())

def budget_documents(documents, max_tokens=2500):
    selected = []
    used_tokens = 0

    for doc in documents:
        content = doc.page_content
        source = doc.metadata.get("source", "")

        tokens = llm.get_num_tokens(
            content + source
        )

        if used_tokens + tokens > max_tokens:
            continue

        selected.append(doc)
        used_tokens += tokens

    return selected