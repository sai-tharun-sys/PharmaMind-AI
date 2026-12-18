from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver

from app.agents.research_agent import workflow


# STEP 1: Define the project directory
BASE_DIR = Path(__file__).resolve().parents[2]


# STEP 2: Create the checkpoint storage directory
CHECKPOINT_DIR = BASE_DIR / ".data"

CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)


# STEP 3: Define the SQLite database location
CHECKPOINT_DB = CHECKPOINT_DIR / "checkpoints.sqlite"


# STEP 4: Define a unique thread ID
config = {
    "configurable": {
        "thread_id": "pharmamind-research-session-001"
    }
}


# STEP 5: Define the initial workflow state
initial_state = {
    "question": "What are the main findings of research report 6?",
    "analyzed_question": "",
    "retrieved_documents": [],
    "answer": "",
    "citations": [],
    "citation_valid": False
}


# STEP 6: Create a SQLite checkpointer
with SqliteSaver.from_conn_string(str(CHECKPOINT_DB)) as checkpointer:

    # STEP 7: Compile the existing workflow with checkpointing
    checkpointed_graph = workflow.compile(
        checkpointer=checkpointer
    )

    # STEP 8: Execute the workflow
    print("\n========== EXECUTING LANGGRAPH WORKFLOW ==========")

    result = checkpointed_graph.invoke(
        initial_state,
        config=config
    )

    # STEP 9: Display the final result
    print("\n========== WORKFLOW RESULT ==========")

    print("Question:", result["question"])

    print("Answer:", result["answer"])

    print("Citations:", result["citations"])

    print("Citation Valid:", result["citation_valid"])

    # STEP 10: Retrieve the saved checkpoint
    print("\n========== SAVED CHECKPOINT ==========")

    saved_state = checkpointed_graph.get_state(config)

    print("Thread ID:", config["configurable"]["thread_id"])

    print("Saved Question:", saved_state.values["question"])

    print("Saved Answer:", saved_state.values["answer"])

    print("Saved Citations:", saved_state.values["citations"])

    # STEP 11: Display checkpoint information
    print("\n========== CHECKPOINT INFORMATION ==========")

    print("Checkpoint ID:", saved_state.config["configurable"]["checkpoint_id"])

    print("Checkpoint saved successfully!")