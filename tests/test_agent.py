from unittest.mock import MagicMock

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage,
    SystemMessage
)

from langgraph.graph import END

from agentic_enterprise_search.agent import nodes
from agentic_enterprise_search.agent.edges import agent_router
from agentic_enterprise_search.agent.state import AnswerVerification


def make_tool_call():
    return AIMessage(
        content="",
        tool_calls=[
            {
                "name": "search_knowledge",
                "args": {
                    "internal_queries": ["remote work"],
                    "web_queries": []
                },
                "id": "call_1"
            }
        ]
    )


def make_search_state():
    return {
        "messages": [
            HumanMessage(content="What is remote work policy?"),
            make_tool_call(),
            ToolMessage(
                content="Employees can work remotely.",
                name="search_knowledge",
                tool_call_id="call_1"
            ),
            AIMessage(
                content="Employees can work remotely.",
                id="draft_1"
            )
        ]
    }


def make_verification(supported, answer):
    return AnswerVerification(
        supported=supported,
        complete=supported,
        answer=answer,
        unsupported_claims=[],
        missing_information=[],
        internal_queries=[],
        web_queries=[]
    )


def test_agent_direct_response(monkeypatch):
    response = AIMessage(content="Hello!")

    mock = MagicMock()
    mock.invoke.return_value = response

    monkeypatch.setattr(nodes, "llm_with_tools", mock)

    state = {
        "messages": [
            HumanMessage(content="Hi")
        ]
    }

    result = nodes.agent_node(state)

    assert result["messages"][0].content == "Hello!"
    assert result["messages"][0].tool_calls == []

    sent_messages = mock.invoke.call_args.args[0]

    assert isinstance(sent_messages[0], SystemMessage)


def test_agent_tool_call(monkeypatch):
    mock = MagicMock()
    mock.invoke.return_value = make_tool_call()

    monkeypatch.setattr(nodes, "llm_with_tools", mock)

    state = {
        "messages": [
            HumanMessage(content="Remote work policy?")
        ]
    }

    result = nodes.agent_node(state)

    calls = result["messages"][0].tool_calls

    assert len(calls) == 1
    assert calls[0]["name"] == "search_knowledge"


def test_route_direct():
    state = {
        "messages": [
            HumanMessage(content="Hi"),
            AIMessage(content="Hello!")
        ]
    }

    assert agent_router(state) == END


def test_route_tools():
    state = {
        "messages": [
            HumanMessage(content="Remote work policy?"),
            make_tool_call()
        ]
    }

    assert agent_router(state) == "tools"


def test_route_verification():
    assert agent_router(
        make_search_state()
    ) == "verify_answer"


def test_previous_search_does_not_trigger_verification():
    state = make_search_state()

    state["messages"].extend([
        HumanMessage(content="Thanks"),
        AIMessage(content="You're welcome!")
    ])

    assert agent_router(state) == END


def test_supported_answer(monkeypatch):
    mock = MagicMock()

    mock.invoke.return_value = make_verification(
        True,
        "Employees can work remotely."
    )

    monkeypatch.setattr(nodes, "answer_verifier", mock)

    result = nodes.verify_answer(make_search_state())

    answer = result["messages"][0]

    assert answer.content == "Employees can work remotely."
    assert answer.id == "draft_1"


def test_corrected_answer(monkeypatch):
    mock = MagicMock()

    mock.invoke.return_value = make_verification(
        True,
        "Corrected answer based on available evidence."
    )

    monkeypatch.setattr(nodes, "answer_verifier", mock)

    result = nodes.verify_answer(make_search_state())

    assert result["messages"][0].content == (
        "Corrected answer based on available evidence."
    )


def test_unsupported_answer(monkeypatch):
    mock = MagicMock()

    mock.invoke.return_value = make_verification(
        False,
        ""
    )

    monkeypatch.setattr(nodes, "answer_verifier", mock)

    result = nodes.verify_answer(make_search_state())

    assert "couldn't verify" in (
        result["messages"][0].content
    )


def test_verifier_receives_evidence(monkeypatch):
    mock = MagicMock()

    mock.invoke.return_value = make_verification(
        True,
        "Employees can work remotely."
    )

    monkeypatch.setattr(nodes, "answer_verifier", mock)

    nodes.verify_answer(make_search_state())

    messages = mock.invoke.call_args.args[0]

    assert "Employees can work remotely." in (
        messages[-1].content
    )

    assert "What is remote work policy?" in (
        messages[-1].content
    )