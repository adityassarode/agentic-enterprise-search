from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel
from agentic_enterprise_search.llm import llm
from pydantic import BaseModel, Field




class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]



class AnswerVerification(BaseModel):
    supported: bool
    complete: bool
    answer: str
    unsupported_claims: list[str]
    missing_information: list[str]
    internal_queries: list[str]
    web_queries: list[str]


answer_verifier = llm.with_structured_output(
    AnswerVerification,
    method="json_schema"
)

