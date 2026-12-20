import pytest

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from agentic_enterprise_search.agent import context


def make_document(content, source="policy.md"):
    return {
        "content": content,
        "source": source
    }


@pytest.fixture
def search_results():
    return {
        "internal": [
            {
                "query": "remote work",
                "results": [
                    make_document("Remote working policy"),
                    make_document("Equipment reimbursement")
                ]
            },
            {
                "query": "paid leave",
                "results": [
                    make_document("Paid leave policy")
                ]
            }
        ],
        "web": [
            {
                "query": "Google benefits",
                "results": [
                    make_document(
                        "Google employee benefits",
                        "https://example.com"
                    )
                ]
            }
        ]
    }


def test_normalize_query():
    assert context.normalize_query(
        "  Remote   WORK "
    ) == "remote work"


def test_current_turn():
    messages = [
        HumanMessage(content="Hello"),
        AIMessage(content="Hi"),
        HumanMessage(content="What is paid leave?"),
        AIMessage(content="Let me explain.")
    ]

    result = context.get_current_turn(messages)

    assert len(result) == 2
    assert result[0].content == "What is paid leave?"


def test_empty_messages():
    assert context.get_current_turn([]) == []


def test_recent_history(monkeypatch):
    monkeypatch.setattr(
        context,
        "count_tokens",
        lambda content: 10
    )

    messages = [
        HumanMessage(content="Hello"),
        AIMessage(content="Hi"),
        HumanMessage(content="Remote work policy?")
    ]

    history = context.get_recent_history(messages)

    assert len(history) == 2
    assert history[0].content == "Hello"
    assert history[1].content == "Hi"


def test_history_token_budget(monkeypatch):
    monkeypatch.setattr(
        context,
        "MAX_HISTORY_TOKENS",
        20
    )

    monkeypatch.setattr(
        context,
        "count_tokens",
        lambda content: 10
    )

    messages = [
        HumanMessage(content="Question one"),
        AIMessage(content="Answer one"),
        HumanMessage(content="Question two"),
        AIMessage(content="Answer two"),
        HumanMessage(content="Current question")
    ]

    history = context.get_recent_history(messages)

    assert len(history) == 2
    assert history[0].content == "Question two"
    assert history[1].content == "Answer two"


def test_history_excludes_old_tool_messages(monkeypatch):
    monkeypatch.setattr(
        context,
        "count_tokens",
        lambda content: 10
    )

    messages = [
        HumanMessage(content="Remote work?"),
        AIMessage(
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
        ),
        ToolMessage(
            content="Remote work evidence",
            tool_call_id="call_1"
        ),
        AIMessage(content="Remote work is supported."),
        HumanMessage(content="What about leave?")
    ]

    history = context.get_recent_history(messages)

    assert len(history) == 2

    assert not any(
        isinstance(message, ToolMessage)
        for message in history
    )


def test_evidence_budget(monkeypatch, search_results):
    monkeypatch.setattr(
        context,
        "count_tokens",
        lambda content: 100
    )

    result = context.budget_evidence(
        search_results,
        max_tokens=200
    )

    documents = [
        doc
        for source in ("internal", "web")
        for group in result[source]
        for doc in group["results"]
    ]

    assert len(documents) == 2


def test_zero_evidence_budget(monkeypatch, search_results):
    monkeypatch.setattr(
        context,
        "count_tokens",
        lambda content: 100
    )

    result = context.budget_evidence(
        search_results,
        max_tokens=0
    )

    for source in ("internal", "web"):
        for group in result[source]:
            assert group["results"] == []


def test_duplicate_evidence(monkeypatch):
    monkeypatch.setattr(
        context,
        "count_tokens",
        lambda content: 10
    )

    document = make_document("Remote working policy")

    results = {
        "internal": [
            {
                "query": "remote work",
                "results": [document]
            },
            {
                "query": "work from home",
                "results": [document]
            }
        ],
        "web": []
    }

    output = context.budget_evidence(results)

    total = sum(
        len(group["results"])
        for group in output["internal"]
    )

    assert total == 1


def test_balanced_evidence(monkeypatch, search_results):
    monkeypatch.setattr(
        context,
        "count_tokens",
        lambda content: 100
    )

    result = context.budget_evidence(
        search_results,
        max_tokens=300
    )

    assert len(result["internal"][0]["results"]) == 1
    assert len(result["internal"][1]["results"]) == 1
    assert len(result["web"][0]["results"]) == 1


def test_preserve_search_errors():
    results = {
        "internal": [
            {
                "query": "remote work",
                "error": "API unavailable",
                "results": []
            }
        ],
        "web": []
    }

    result = context.budget_evidence(results)

    assert result["internal"][0]["error"] == "API unavailable"