from src.agentic_enterprise_search.agent.graph import workflow
from langchain_core.messages import HumanMessage
import traceback

thread_id = "2"
config = {"configurable": {"thread_id": thread_id}}

while True:
    user_question = input("\nYou: ").strip()

    if user_question.lower() in ["exit", "quit"]:
        break

    if not user_question:
        continue

    initial_state = {
        "question": user_question,
        "messages": [HumanMessage(content=user_question)],
        "retrieval_retries": 0,
        "correction_retries": 0
    }

    try:
        result = workflow.invoke(initial_state, config=config)
        print("\nAI:", result["answer"])

    except Exception as error:
        print(f"\nError: {error}")
        traceback.print_exc()