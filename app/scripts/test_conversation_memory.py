from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver

from langchain_core.messages import HumanMessage

from app.agents.conversation_agent import conversation_workflow


# STEP 1: Define database location
BASE_DIR = Path(__file__).resolve().parents[2]

CHECKPOINT_DIR = BASE_DIR / ".data"

CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)

CHECKPOINT_DB = CHECKPOINT_DIR / "conversation_memory.sqlite"


# STEP 2: Create conversation thread
config = {
    "configurable": {
        "thread_id": "researcher-session-001"
    }
}


# STEP 3: Open SQLite checkpointer
with SqliteSaver.from_conn_string(str(CHECKPOINT_DB)) as checkpointer:

    # STEP 4: Compile workflow
    conversation_graph = conversation_workflow.compile(
        checkpointer=checkpointer
    )

    # STEP 5: First conversation
    print("\n========== FIRST INTERACTION ==========")

    first_result = conversation_graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content="What are the findings of research report 6?"
                )
            ]
        },
        config=config
    )

    print("\nAI Response:")
    print(first_result["messages"][-1].content)

    # STEP 6: Second conversation
    print("\n========== SECOND INTERACTION ==========")

    second_result = conversation_graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content="Can you explain those findings in simpler language?"
                )
            ]
        },
        config=config
    )

    print("\nAI Response:")
    print(second_result["messages"][-1].content)

    # STEP 7: Display conversation history
    print("\n========== COMPLETE CONVERSATION HISTORY ==========")

    final_state = conversation_graph.get_state(config)

    for message in final_state.values["messages"]:

        print(f"\n{message.type.upper()}:")

        print(message.content)