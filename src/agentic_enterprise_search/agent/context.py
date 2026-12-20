import json
import tiktoken

encoding = tiktoken.get_encoding("o200k_harmony")
from langchain_core.messages import HumanMessage, AIMessage


from agentic_enterprise_search.config import (
    MAX_HISTORY_TOKENS,
    MAX_EVIDENCE_TOKENS
)


def normalize_query(query: str) -> str:
    return " ".join(query.lower().split())


def count_tokens(content: str) -> int:
    return len(
        encoding.encode(
            content,
            disallowed_special=()
        )
    )


def get_current_turn(messages):

    for i in range(len(messages) - 1, -1, -1):

        if isinstance(messages[i], HumanMessage):
            return messages[i:]

    return messages


def get_recent_history(messages):

    current_turn = get_current_turn(messages)

    previous_messages = messages[:-len(current_turn)] \
        if current_turn else messages

    history = [
        message
        for message in previous_messages
        if isinstance(message, (HumanMessage, AIMessage))
        and not getattr(message, "tool_calls", [])
    ]

    selected = []
    used_tokens = 0

    for message in reversed(history):

        tokens = count_tokens(str(message.content))

        if used_tokens + tokens > MAX_HISTORY_TOKENS:
            break

        selected.append(message)
        used_tokens += tokens

    return list(reversed(selected))


def budget_evidence(
    results: dict,
    max_tokens: int = MAX_EVIDENCE_TOKENS
):

    output = {
        "internal": [],
        "web": []
    }

    seen = set()
    used_tokens = 0

    groups = [
        (source_type, group)
        for source_type in ("internal", "web")
        for group in results.get(source_type, [])
    ]

    for source_type, group in groups:

        entry = {
            "query": group["query"],
            "results": []
        }

        if "error" in group:
            entry["error"] = group["error"]

        output[source_type].append(entry)

    # Select results round by round so each query
    # gets an opportunity to contribute evidence.

    max_results = max(
        (
            len(group.get("results", []))
            for _, group in groups
        ),
        default=0
    )

    entries = (
        output["internal"] + output["web"]
    )

    for index in range(max_results):

        for entry, (_, group) in zip(entries, groups):

            documents = group.get("results", [])

            if index >= len(documents):
                continue

            doc = documents[index]

            key = (
                doc.get("source", ""),
                doc.get("content", "")
            )

            if key in seen:
                continue

            tokens = count_tokens(
                json.dumps(doc, ensure_ascii=False)
            )

            if used_tokens + tokens > max_tokens:
                continue

            entry["results"].append(doc)

            seen.add(key)
            used_tokens += tokens

    return output