from langchain_core.messages import HumanMessage
from agentic_enterprise_search.agent.graph import workflow
from rich import print
import uuid


config = {
    "configurable": {
        "thread_id": str(uuid.uuid4())
    },
    "recursion_limit": 25
}


while True:

    user_input = input("\nYou: ").strip()

    if user_input.lower() in ["exit", "quit"]:
        break

    if not user_input:
        continue

    try:

        result = workflow.invoke(
            {
                "messages": [
                    HumanMessage(content=user_input)
                ]
            },
            config=config
        )

        print(
            "\nAI:",
            result["messages"][-1].content
        )

    except Exception as error:
        print("\nError:", error)