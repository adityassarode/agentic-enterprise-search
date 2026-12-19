from copy import deepcopy
from unittest.mock import patch

import pytest
from langchain_core.documents import Document

from agentic_enterprise_search.retriever.reranker import (
    rerank_documents,
)


MODEL_PATH = (
    "agentic_enterprise_search.retriever.reranker.get_model"
)


@pytest.fixture
def documents():
    return [
        Document(
            page_content="Employee benefits",
            metadata={"source": "benefits"},
        ),
        Document(
            page_content="Parental leave policy",
            metadata={"source": "leave"},
        ),
        Document(
            page_content="Engineering guidelines",
            metadata={"source": "engineering"},
        ),
    ]


@pytest.fixture
def mock_model():
    with patch(MODEL_PATH) as model:
        model.return_value.predict.return_value = [
            0.4, 0.9, 0.1
        ]
        yield model


def test_empty_documents(mock_model):
    results = rerank_documents("leave policy", [])

    assert results == []
    mock_model.assert_not_called()


def test_top_k_zero(documents, mock_model):
    results = rerank_documents(
        "leave policy", documents, top_k=0
    )

    assert results == []
    mock_model.assert_not_called()


def test_top_k_larger_than_input(documents, mock_model):
    results = rerank_documents(
        "leave policy", documents, top_k=10
    )

    assert len(results) == 3


def test_score_ordering(documents, mock_model):
    results = rerank_documents(
        "leave policy", documents, top_k=3
    )

    assert results == [
        documents[1],
        documents[0],
        documents[2],
    ]


def test_top_k_limit(documents, mock_model):
    results = rerank_documents(
        "leave policy", documents, top_k=1
    )

    assert results == [documents[1]]


def test_metadata_not_mutated(documents, mock_model):
    original_metadata = [
        deepcopy(doc.metadata) for doc in documents
    ]

    rerank_documents("leave policy", documents)

    assert [
        doc.metadata for doc in documents
    ] == original_metadata


@pytest.mark.slow
def test_real_cross_encoder(documents):
    results = rerank_documents(
        "What is the parental leave policy?",
        documents,
        top_k=1,
    )

    assert len(results) == 1
    assert results[0].page_content == "Parental leave policy"