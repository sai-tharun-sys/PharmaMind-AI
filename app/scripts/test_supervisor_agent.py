from pathlib import Path

from dotenv import load_dotenv

from langgraph.checkpoint.sqlite import SqliteSaver

from langgraph.store.postgres import PostgresStore

from app.core.config import DATABASE_URL

from app.agents.supervisor_agent import build_supervisor_agent


# =====================================================
# STEP 1: LOAD ENVIRONMENT
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


# =====================================================
# STEP 2: DATABASE CONFIGURATION
# =====================================================

POSTGRES_DSN = DATABASE_URL.set(
    drivername="postgresql"
).render_as_string(
    hide_password=False
)

CHECKPOINT_DIR = (
    BASE_DIR / ".data" / "checkpoints"
)

CHECKPOINT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

CHECKPOINT_DB = (
    CHECKPOINT_DIR / "supervisor_test.sqlite"
)


# =====================================================
# STEP 3: TEST CONFIGURATION
# =====================================================

DOCUMENT_ID = 6

USER_ID = "researcher-demo-001"

THREAD_ID = "supervisor-session-001"

QUESTION = (
    "What are the main findings of research report 6?"
)


# =====================================================
# STEP 4: EXECUTE SUPERVISOR
# =====================================================

print("\n========== PHARMAMIND SUPERVISOR TEST ==========")

with SqliteSaver.from_conn_string(
    str(CHECKPOINT_DB)
) as checkpointer:

    with PostgresStore.from_conn_string(
        POSTGRES_DSN
    ) as memory_store:

        memory_store.setup()

        supervisor = build_supervisor_agent(
            document_id=DOCUMENT_ID,
            checkpointer=checkpointer,
            store=memory_store,
            user_id=USER_ID
        )

        # Execute complete workflow
        result = supervisor.invoke({

            "question": QUESTION,

            "document_id": DOCUMENT_ID,

            "thread_id": THREAD_ID,

            "answer": "",

            "context": "",

            "retrieved_chunk_ids": [],

            "review_report": {},

            "final_status": ""

        })


# =====================================================
# STEP 5: DISPLAY FINAL RESULT
# =====================================================

print("\n========== SUPERVISOR FINAL RESULT ==========")

print("\nQuestion:")
print(result["question"])

print("\nResearch Answer:")
print(result["answer"])

print("\nRetrieved Chunk IDs:")
print(result["retrieved_chunk_ids"])

print("\nReview Report:")
print(result["review_report"])

print("\nFinal Status:")
print(result["final_status"])

print("\n========== SUPERVISOR TEST COMPLETED ==========")