from typing import TypedDict, Annotated
from agentic_enterprise_search.llm import llm
from langchain_core.documents import Document
from pydantic import BaseModel , Field
from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
from typing import Literal

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    question: str
    query: str
    documents: list[Document]
    documents_relevant: bool
    answer: str
    answer_supported: bool
    feedback: str
    sufficient_information: bool
    supported: bool
    retrieval_retries: int 
    correction_retries: int 

    route: Literal["retrieve", "direct", "web_search"]
    reasoning: str

class DocumentGrade(BaseModel):
    sufficient_information: bool = Field(
        description="Whether the retrieved documents contain enough information to answer the question."
    )

    feedback: str = Field(
        description="Reason for the decision and any missing information."
    )




class AnswerVerification(BaseModel):
    supported: bool = Field(
        description="Whether the answer is accurate and supported by the source documents."
    )

    feedback: str = Field(
        description="Verification findings and specific issues requiring correction."
    )


from typing import Literal
from pydantic import BaseModel, Field


class QueryIntent(BaseModel):
    route: Literal["retrieve", "direct", "web_search"] = Field(
        description="The appropriate route for the user query."
    )

    reasoning: str = Field(
        description="Brief explanation of the routing decision."
    )
    query: str



class QueryRewrite(BaseModel):
    query: str
    route: Literal["retrieve", "web_search"]



grader = llm.with_structured_output(
    DocumentGrade,
    method="json_schema"
)

answer_verifier = llm.with_structured_output(
    AnswerVerification,
    method="json_schema"
)

query_intent = llm.with_structured_output(
    QueryIntent,
    method="json_schema"
)

query_rewriter = llm.with_structured_output(
    QueryRewrite,
    method="json_schema"
)
