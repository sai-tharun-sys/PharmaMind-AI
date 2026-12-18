from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver

from app.agents.supervisor_agent import build_supervisor_agent


# Locate the project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Define checkpoint storage
CHECKPOINT_DIR = BASE_DIR / ".data" / "checkpoints"

CHECKPOINT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

CHECKPOINT_DB = (
    CHECKPOINT_DIR / "supervisor_memory.sqlite"
)

# Supervisor conversation ID
THREAD_ID = "nvt204-supervisor-session-001"


# Define research tasks
TEST_CASES = [

    (
        "RESEARCH QUESTION",
        "What was the objective of the NVT-204 study?"
    ),

    (
        "DOCUMENT SUMMARY",
        "Summarize the NVT-204 research report."
    ),

    (
        "SCIENTIFIC ANALYSIS",
        "Analyze the NVT-204 methodology and limitations."
    )

]


# Open persistent SQLite storage
with SqliteSaver.from_conn_string(
    str(CHECKPOINT_DB)
) as checkpointer:

    # Build Supervisor with checkpointing
    supervisor = build_supervisor_agent(
        checkpointer=checkpointer
    )

    # Identify this conversation
    config = {
        "configurable": {
            "thread_id": THREAD_ID
        }
    }

    # Execute all three tasks
    for test_name, question in TEST_CASES:

        print("\n" + "=" * 60)

        print(test_name)

        print("=" * 60)

        print("Researcher Question:", question)

        result = supervisor.invoke(
            {
                "question": question,
                "document_id": 7,
                "top_k": 5,
                "candidate_k": 9
            },
            config=config
        )

        print("\nSupervisor Route:")
        print(result["route"])

        print("\nFinal Answer:")
        print(result["answer"])

        print("\nCitation Valid:")
        print(result["citation_valid"])

    # Retrieve latest saved state
    snapshot = supervisor.get_state(config)

    print("\n" + "=" * 60)

    print("SUPERVISOR MEMORY VERIFICATION")

    print("=" * 60)

    # Display workflow history
    trace = snapshot.values.get(
        "workflow_trace",
        []
    )

    print("Total workflow events:", len(trace))

    for event in trace:

        print(event)

    print("\nThread ID:", THREAD_ID)

    print("Supervisor checkpoint saved successfully!")