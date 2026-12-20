from langchain_groq import ChatGroq
import agentic_enterprise_search.config


llm = ChatGroq(
    model="openai/gpt-oss-20b",
    reasoning_effort="low"
)

