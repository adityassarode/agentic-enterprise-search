# Agentic Enterprise Search

An adaptive enterprise search and knowledge retrieval system built with LangGraph, combining hybrid search, intelligent query routing, self-correcting retrieval and source-grounded answer generation.

## Overview

Traditional RAG applications typically follow a fixed pipeline: retrieve documents, pass them to an LLM and generate an answer.

However, not every query requires retrieval, retrieved documents may not always be relevant, and generated answers may not be supported by the available evidence.

Agentic Enterprise Search explores a more adaptive approach, where the agent can determine when to retrieve information, evaluate retrieval quality, reformulate queries, search external sources and verify answers before returning them to the user.

## Architecture

![Agentic Enterprise Search Architecture](./assets/agentic-enterprise-search.png)

The workflow is orchestrated using LangGraph, with conditional routing and feedback loops that allow the agent to adapt its execution based on the query, retrieved documents and generated response.

## Core Features

| Feature | Description |
|---|---|
| Query Routing | Determines whether a query requires knowledge retrieval or a direct response. |
| Hybrid Retrieval | Combines dense vector search with BM25 keyword-based retrieval. |
| Document Reranking | Uses a cross-encoder to improve the relevance of retrieved documents. |
| Retrieval Evaluation | Evaluates whether retrieved documents provide sufficient information. |
| Query Rewriting | Reformulates queries when initial retrieval is insufficient. |
| Web Search | Retrieves external information when the internal knowledge base is insufficient. |
| Answer Verification | Evaluates generated answers against retrieved evidence. |
| Source Citations | Provides references to the documents supporting an answer. |
| Conversation Memory | Maintains conversation state across interactions using persistent checkpointing. |

## Knowledge Base

The project uses the publicly available [GitLab Handbook](https://handbook.gitlab.com/) as its enterprise knowledge base.

The handbook provides real-world organizational documentation covering company policies, engineering practices, internal processes and operational guidelines, making it a useful dataset for exploring enterprise knowledge retrieval.

## Technology Stack

| Technology | Usage |
|---|---|
| Python | Core application development |
| LangGraph | Stateful agent orchestration |
| LangChain | LLM and retrieval integrations |
| ChromaDB | Vector storage and semantic search |
| BM25 | Keyword-based retrieval |
| Sentence Transformers | Embeddings and cross-encoder reranking |
| Groq & Gemini | LLM inference |
| SQLite | Persistent conversation state |
| LangSmith | Observability, tracing and debugging |
| uv | Dependency and environment management |

## Project Structure

```
agentic-enterprise-search/
├── src/
│   └── agentic_enterprise_search/
│       ├── ingestion/
│       ├── retriever/
│       ├── agent/
│       ├── memory/
│       ├── config.py
│       └── llm.py
├── assets/
│   └── agentic-enterprise-search.webp
├── data/
├── tests/
├── main.py
├── app.py
├── pyproject.toml
└── README.md
```

## Design Goals

- Retrieve relevant information using complementary search techniques.
- Avoid unnecessary retrieval and model calls.
- Recover from insufficient or irrelevant retrieval results.
- Reduce unsupported answers through evidence-based verification.
- Maintain traceability between generated answers and their sources.
- Keep retrieval, orchestration and model integrations modular.

## Development Status

Currently under active development. The architecture and features described above represent the intended system design. Implementation, testing and evaluation are in progress.

## License

See [LICENSE](./LICENSE) for details.