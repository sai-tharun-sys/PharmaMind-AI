from typing import TypedDict, Annotated

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

from langchain_core.messages import HumanMessage, AIMessage


# STEP 1: Define conversation state
class ConversationState(TypedDict):
    messages: Annotated[list, add_messages]


# STEP 2: Create response node
def generate_response(state: ConversationState):

    messages = state["messages"]

    last_message = messages[-1]

    question = last_message.content

    print("\nResearch Assistant received:", question)

    # Demonstration response logic
    if "research report 6" in question.lower():

        answer = (
            "Research report 6 discusses experimental findings "
            "and indicates that additional testing is required."
        )

    elif "those findings" in question.lower():

        answer = (
            "The findings refer to research report 6. "
            "The report discusses experimental results and "
            "the need for additional testing."
        )

    else:

        answer = (
            "I am PharmaMind AI. "
            "I can help you research pharmaceutical documents."
        )

    return {
        "messages": [AIMessage(content=answer)]
    }


# STEP 3: Create workflow
workflow = StateGraph(ConversationState)


# STEP 4: Register node
workflow.add_node("generate_response", generate_response)


# STEP 5: Define workflow connections
workflow.add_edge(START, "generate_response")

workflow.add_edge("generate_response", END)


# STEP 6: Export workflow
conversation_workflow = workflow