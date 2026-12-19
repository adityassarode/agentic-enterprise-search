from agentic_enterprise_search.llm import llm
from agentic_enterprise_search.agent.state import grader, DocumentGrade, AgentState,answer_verifier,query_intent,query_rewriter
from langchain_core.messages import SystemMessage, HumanMessage,AIMessage
from agentic_enterprise_search.agent.prompts import CHECK_RETRIEVED_DOCUMENTS_PROMPT,GENERATE_ANSWER_PROMPT,REWRITE_QUERY_PROMPT,VERIFY_ANSWER_PROMPT,CORRECT_ANSWER_PROMPT,UNDERSTAND_QUERY_PROMPT,DIRECT_ANSWER_PROMPT
from langchain_core.documents import Document
from typing import Literal
from agentic_enterprise_search.agent.tools import search_documents,search_tool

def check_retrieved_documents(state: AgentState) -> AgentState:
    question = state["question"]
    documents = state["documents"]

    docs = "\n\n".join([f"Document {i+1}:\n{doc.page_content}" for i, doc in enumerate(documents)])
    result = grader.invoke([
        SystemMessage(content=CHECK_RETRIEVED_DOCUMENTS_PROMPT),
        HumanMessage(content=f"Question: {question}\n\nRetrieved Documents:\n{docs}"),
    ])
    sufficient_information = result.sufficient_information
    feedback = result.feedback

    # Debug logs
    print("Documents sufficient:", result.sufficient_information)
    print("Feedback:", result.feedback)

    return AgentState(sufficient_information=sufficient_information, feedback=feedback)

def genrate_answer(state: AgentState) -> AgentState:
    question = state["question"]
    answer = state["answer"]
    documents = state["documents"]
    messages = state["messages"]

    docs = "\n\n".join([f"Document {i+1}:\n{doc.page_content}" for i, doc in enumerate(documents)])
    result = llm.invoke([
        SystemMessage(content=GENERATE_ANSWER_PROMPT),
        *messages[:-1],
        HumanMessage(content=f"Question: {question}\n\nRetrieved Documents:\n{docs}")])

    #debug log
    print("Answer generated successfully")

    answer = result.content
    return AgentState(answer=answer)

def rewrite_quary(state: AgentState) -> AgentState:
    question = state["question"]
    query = state["query"]
    feedback = state["feedback"]
    retrieval_retries = state["retrieval_retries"] + 1


    result = query_rewriter.invoke([
        SystemMessage(content=REWRITE_QUERY_PROMPT),
        HumanMessage(content=f"Original Question: {question}\n\nPrevious Query: {query}\n\nFeedback: {feedback}")])
    new_query = result.query
    router = result.route

    #debug log
    print("Rewritten query:", result.query)
    print("New route:", result.route)

    return AgentState(query=new_query, retrieval_retries=retrieval_retries, route=router)


def verify_answer(state: AgentState) -> AgentState:
    question = state["question"]
    answer = state["answer"]
    documents = state["documents"]

    #debug log
    print("Verifying answer...")
    
    docs = "\n\n".join([f"Document {i+1}:\n{doc.page_content}" for i, doc in enumerate(documents)])
    result = answer_verifier.invoke([
        SystemMessage(content=VERIFY_ANSWER_PROMPT),
        HumanMessage(content=f"Question: {question}\n\nAnswer: {answer}\n\nRetrieved Documents:\n{docs}")])
    supported = result.supported
    feedback = result.feedback

    # Debug logs
    print("Answer supported:", supported)
    print("Verification feedback:", feedback)

    return AgentState(supported=supported, feedback=feedback)

def correct_answer(state: AgentState) -> AgentState:
    question = state["question"]
    answer = state["answer"]
    feedback = state["feedback"]
    correction_retries = state["correction_retries"] + 1
    result = llm.invoke([
        SystemMessage(content=CORRECT_ANSWER_PROMPT),
        HumanMessage(content=f"Question: {question}\n\nAnswer: {answer}\n\nFeedback: {feedback}")])
    corrected_answer = result.content
    return AgentState(answer=corrected_answer, correction_retries=correction_retries)

def understand_query(state: AgentState) -> AgentState:
    messages = state["messages"]

    result = query_intent.invoke([
        SystemMessage(content=UNDERSTAND_QUERY_PROMPT),
        *messages])
    route = result.route
    reasoning = result.reasoning
    query=result.query

    # Debug logs
    print("Route:", result.route)
    print("Search query:", result.query)
    print("Reasoning:", result.reasoning)

    return AgentState(route=route, reasoning=reasoning, query=query)

def direct_answer(state: AgentState) -> AgentState:
    messages = state["messages"]

    result = llm.invoke([
        SystemMessage(content=DIRECT_ANSWER_PROMPT),
        *messages])
    answer = result.content
    return AgentState(answer=answer)

def retrieve_documents(state: AgentState):
    documents = search_documents.invoke({
        "query": state["query"]
    })

    return {"documents": documents}

def web_search(state: AgentState) -> AgentState:
    query = state["query"]

    response = search_tool.invoke({
        "query": query
    })

    results = response["results"]

    documents = [
        Document(
            page_content=result["content"],
            metadata={
                "source": result["url"],
                "title": result.get("title", "")
            }
        )
        for result in results
    ]

    return AgentState(documents=documents)



def insufficient_information(state: AgentState):
    return {
        "answer": "I couldn't find enough relevant information "
                  "to answer your question reliably."
    }

def answer_with_citations(state: AgentState):
    answer = state["answer"]
    documents = state["documents"]

    sources = "\n".join(
        f"[{i}] {doc.metadata.get('source', 'Unknown source')}"
        for i, doc in enumerate(documents, start=1)
    )

    final_answer = f"{answer}\n\n**Sources:**\n{sources}"

    return {
        "messages": [AIMessage(content=final_answer)]
    }


def unable_to_verify(state: AgentState):
    return {
        "messages": [
            AIMessage(
                content=(
                    "I couldn't verify the answer against the "
                    "available sources. I don't have enough "
                    "reliable information to provide an accurate answer."
                )
            )
        ]
    }

def final_response(state: AgentState) -> AgentState:
    return AgentState(
        messages=[AIMessage(content=state["answer"])]
    )
