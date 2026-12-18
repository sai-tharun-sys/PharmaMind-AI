import os

from pathlib import Path
from dotenv import load_dotenv

# Locate project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Enable stricter checkpoint deserialization
os.environ.setdefault(
    "LANGGRAPH_STRICT_MSGPACK",
    "true"
)

from langgraph.checkpoint.sqlite import SqliteSaver

from langchain_core.messages import HumanMessage

from app.agents.research_agent import build_research_agent


# Select the research document
DOCUMENT_ID = 7

# Create checkpoint storage folder
CHECKPOINT_DIR = BASE_DIR / ".data" / "checkpoints"

CHECKPOINT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# SQLite database location
CHECKPOINT_DB = CHECKPOINT_DIR / "research_assistant.sqlite"

# Conversation identifier
THREAD_ID = "nvt204-research-session-002"


# Open SQLite checkpoint storage
with SqliteSaver.from_conn_string(
    str(CHECKPOINT_DB)
) as checkpointer:

    # Build agent with persistent memory
    agent = build_research_agent(
        document_id=DOCUMENT_ID,
        checkpointer=checkpointer
    )

    # Identify the conversation
    config = {
        "configurable": {
            "thread_id": THREAD_ID
        }
    }

    # -------------------------------
    # FIRST CONVERSATION
    # -------------------------------

    question_1 = (
        "What was the objective of the NVT-204 study?"
    )

    print("\nFIRST RESEARCH QUESTION")
    print("=" * 60)

    result_1 = agent.invoke(
        {
            "messages": [
                HumanMessage(content=question_1)
            ]
        },
        config=config
    )

    print("Question:", question_1)

    print("\nAnswer:")

    print(result_1["messages"][-1].content)

    # -------------------------------
    # SECOND CONVERSATION
    # -------------------------------

    question_2 = (
        "Which three laboratory markers were evaluated?"
    )

    print("\n\nSECOND RESEARCH QUESTION")
    print("=" * 60)

    result_2 = agent.invoke(
        {
            "messages": [
                HumanMessage(content=question_2)
            ]
        },
        config=config
    )

    print("Question:", question_2)

    print("\nAnswer:")

    print(result_2["messages"][-1].content)

    # -------------------------------
    # CHECK CONVERSATION MEMORY
    # -------------------------------

    snapshot = agent.get_state(config)

    print("\n\nMEMORY VERIFICATION")
    print("=" * 60)

    print(
        "Total messages stored:",
        len(snapshot.values["messages"])
    )

    print("Thread ID:", THREAD_ID)

    print("Checkpoint database:", CHECKPOINT_DB)

    print("\nConversation memory saved successfully!")