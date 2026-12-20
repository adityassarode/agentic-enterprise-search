import pytest

from uuid import uuid4
from unittest.mock import MagicMock

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from langchain_core.tools import tool

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import InMemorySaver

from agentic_enterprise_search.agent import nodes
from agentic_enterprise_search.agent.edges import agent_router

from agentic_enterprise_search.agent.state import (
    AgentState,
    AnswerVerification
)


@tool
def search_knowledge(
    internal_queries: list[str],
    web_queries: list[str]
) -> dict:
    """Mock company and web search for workflow testing."""

    return {
        "internal": [
            {
                "query": query,
                "results": [
                    {
                        "content": "Employees can work remotely.",
                        "source": "remote.md"
                    }
                ]
            }
            for query in internal_queries
        ],
        "web": [
            {
                "query": query,
                "results": [
                    {
                        "content": "Public employee benefits.",
                        "source": "https://example.com"
                    }
                ]
            }
            for query in web_queries
        ]
    }


@pytest.fixture
def workflow():
    graph = StateGraph(AgentState)

    graph.add_node("agent", nodes.agent_node)

    graph.add_node(
        "tools",
        ToolNode(
            [search_knowledge],
            handle_tool_errors=True
        )
    )

    graph.add_node(
        "verify_answer",
        nodes.verify_answer
    )

    graph.add_edge(START, "agent")

    graph.add_conditional_edges(
        "agent",
        agent_router
    )

    graph.add_edge("tools", "agent")
    graph.add_edge("verify_answer", END)

    return graph.compile(
        checkpointer=InMemorySaver()
    )


@pytest.fixture
def config():
    return {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 12
    }


@pytest.fixture
def mock_agent(monkeypatch):
    mock = MagicMock()

    monkeypatch.setattr(
        nodes,
        "llm_with_tools",
        mock
    )

    return mock


@pytest.fixture
def mock_verifier(monkeypatch):
    mock = MagicMock()

    mock.invoke.return_value = AnswerVerification(
        supported=True,
        complete=True,
        answer="Verified remote work policy.",
        unsupported_claims=[],
        missing_information=[],
        internal_queries=[],
        web_queries=[]
    )

    monkeypatch.setattr(
        nodes,
        "answer_verifier",
        mock
    )

    return mock


def make_search_call(internal, web):
    return AIMessage(
        content="",
        tool_calls=[
            {
                "name": "search_knowledge",
                "args": {
                    "internal_queries": internal,
                    "web_queries": web
                },
                "id": str(uuid4())
            }
        ]
    )


def test_direct_workflow(
    workflow,
    config,
    mock_agent,
    mock_verifier
):
    mock_agent.invoke.return_value = AIMessage(
        content="Hello!"
    )

    result = workflow.invoke(
        {"messages": [HumanMessage(content="Hi")]},
        config=config
    )

    assert result["messages"][-1].content == "Hello!"
    assert mock_agent.invoke.call_count == 1

    mock_verifier.invoke.assert_not_called()


def test_internal_search_workflow(
    workflow,
    config,
    mock_agent,
    mock_verifier
):
    mock_agent.invoke.side_effect = [
        make_search_call(["remote work"], []),
        AIMessage(content="Employees can work remotely.")
    ]

    result = workflow.invoke(
        {
            "messages": [
                HumanMessage(content="Remote work policy?")
            ]
        },
        config=config
    )

    assert result["messages"][-1].content == (
        "Verified remote work policy."
    )

    assert mock_agent.invoke.call_count == 2
    assert mock_verifier.invoke.call_count == 1

    assert any(
        isinstance(message, ToolMessage)
        for message in result["messages"]
    )


def test_combined_search_workflow(
    workflow,
    config,
    mock_agent,
    mock_verifier
):
    mock_agent.invoke.side_effect = [
        make_search_call(
            ["remote work", "paid leave"],
            ["Google remote work", "Google paid leave"]
        ),
        AIMessage(content="Company policy comparison.")
    ]

    result = workflow.invoke(
        {
            "messages": [
                HumanMessage(
                    content="Compare our policies with Google."
                )
            ]
        },
        config=config
    )

    tool_messages = [
        message
        for message in result["messages"]
        if isinstance(message, ToolMessage)
    ]

    assert len(tool_messages) == 1
    assert "internal" in tool_messages[0].content
    assert "web" in tool_messages[0].content

    assert mock_agent.invoke.call_count == 2
    assert mock_verifier.invoke.call_count == 1


def test_verification_replaces_draft(
    workflow,
    config,
    mock_agent,
    mock_verifier
):
    mock_agent.invoke.side_effect = [
        make_search_call(["remote work"], []),
        AIMessage(
            content="Unverified draft",
            id="draft_1"
        )
    ]

    result = workflow.invoke(
        {
            "messages": [
                HumanMessage(content="Remote work?")
            ]
        },
        config=config
    )

    drafts = [
        message
        for message in result["messages"]
        if message.id == "draft_1"
    ]

    assert len(drafts) == 1
    assert drafts[0].content == "Verified remote work policy."


def test_conversation_memory(
    workflow,
    config,
    mock_agent,
    mock_verifier
):
    mock_agent.invoke.side_effect = [
        AIMessage(content="Hello Aditya!"),
        AIMessage(content="Your name is Aditya.")
    ]

    workflow.invoke(
        {
            "messages": [
                HumanMessage(content="My name is Aditya.")
            ]
        },
        config=config
    )

    result = workflow.invoke(
        {
            "messages": [
                HumanMessage(content="What is my name?")
            ]
        },
        config=config
    )

    assert len(result["messages"]) == 4

    sent_messages = mock_agent.invoke.call_args.args[0]

    assert any(
        message.content == "My name is Aditya."
        for message in sent_messages
    )


def test_thread_isolation(
    workflow,
    mock_agent,
    mock_verifier
):
    mock_agent.invoke.side_effect = [
        AIMessage(content="First conversation"),
        AIMessage(content="Second conversation")
    ]

    first_config = {
        "configurable": {"thread_id": "thread_1"}
    }

    second_config = {
        "configurable": {"thread_id": "thread_2"}
    }

    workflow.invoke(
        {
            "messages": [
                HumanMessage(content="First thread")
            ]
        },
        config=first_config
    )

    result = workflow.invoke(
        {
            "messages": [
                HumanMessage(content="Second thread")
            ]
        },
        config=second_config
    )

    assert len(result["messages"]) == 2

    assert not any(
        message.content == "First thread"
        for message in result["messages"]
    )