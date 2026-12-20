import pytest

from copy import deepcopy
from unittest.mock import MagicMock

from langchain_core.documents import Document
from agentic_enterprise_search.retriever import reranker


@pytest.fixture
def documents():
    return [
        Document(
            page_content="Remote working policy",
            metadata={"source": "remote.md"}
        ),
        Document(
            page_content="Employee leave policy",
            metadata={"source": "leave.md"}
        ),
        Document(
            page_content="Company history",
            metadata={"source": "history.md"}
        )
    ]


@pytest.fixture
def mock_model(monkeypatch):
    model = MagicMock()
    model.predict.return_value = [0.8, 0.95, 0.1]

    monkeypatch.setattr(reranker, "model", model)

    return model


def test_empty_documents(mock_model):
    assert reranker.rerank_documents("policy", []) == []

    mock_model.predict.assert_not_called()


def test_top_k_zero(documents, mock_model):
    results = reranker.rerank_documents(
        "policy",
        documents,
        top_k=0
    )

    assert results == []
    mock_model.predict.assert_not_called()


def test_negative_top_k(documents, mock_model):
    results = reranker.rerank_documents(
        "policy",
        documents,
        top_k=-1
    )

    assert results == []


def test_top_k_larger_than_input(documents, mock_model):
    results = reranker.rerank_documents(
        "policy",
        documents,
        top_k=10
    )

    assert len(results) == len(documents)


def test_score_ordering(documents, mock_model):
    results = reranker.rerank_documents(
        "leave policy",
        documents,
        top_k=3
    )

    assert results == [
        documents[1],
        documents[0],
        documents[2]
    ]


def test_top_k_limit(documents, mock_model):
    results = reranker.rerank_documents(
        "leave",
        documents,
        top_k=2
    )

    assert len(results) == 2


def test_metadata_not_mutated(documents, mock_model):
    original = deepcopy(documents)

    reranker.rerank_documents(
        "policy",
        documents,
        top_k=3
    )

    assert documents == original


def test_batch_inference(documents, mock_model):
    reranker.rerank_documents(
        "policy",
        documents,
        top_k=3
    )

    mock_model.predict.assert_called_once()

    pairs = mock_model.predict.call_args.args[0]

    assert len(pairs) == len(documents)