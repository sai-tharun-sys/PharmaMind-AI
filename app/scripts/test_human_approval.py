from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.store.postgres import PostgresStore
from langgraph.types import Command

from app.agents.supervisor_agent import build_supervisor_agent
from app.core.config import DATABASE_URL


# =====================================================
# STEP 1: CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[2]

CHECKPOINT_DIR = BASE_DIR / ".data" / "checkpoints"

CHECKPOINT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

CHECKPOINT_PATH = (
    CHECKPOINT_DIR / "human_approval.sqlite"
)

POSTGRES_DSN = DATABASE_URL.set(
    drivername="postgresql"
).render_as_string(
    hide_password=False
)

USER_ID = "researcher-demo-001"

# Use a document ID that does not exist.
# This should produce no retrieved evidence and
# trigger the human-review branch.

DOCUMENT_ID = 999999

THREAD_ID = "human-approval-test-001"


# =====================================================
# STEP 2: START CHECKPOINTER AND MEMORY STORE
# =====================================================

def test_human_approval():

    with SqliteSaver.from_conn_string(
        str(CHECKPOINT_PATH)
    ) as checkpointer:

        with PostgresStore.from_conn_string(
            POSTGRES_DSN
        ) as memory_store:

            memory_store.setup()

            # =================================================
            # STEP 3: BUILD SUPERVISOR AGENT
            # =================================================

            supervisor = build_supervisor_agent(
                document_id=DOCUMENT_ID,
                checkpointer=checkpointer,
                store=memory_store,
                user_id=USER_ID
            )

            config = {
                "configurable": {
                    "thread_id": THREAD_ID
                }
            }

            # =================================================
            # STEP 4: START RESEARCH WORKFLOW
            # =================================================

            initial_state = {

                "question": (
                    "Summarize the important findings "
                    "from the selected research document."
                ),

                "document_id": DOCUMENT_ID,

                "thread_id": THREAD_ID,

                "answer": "",

                "context": "",

                "retrieved_chunk_ids": [],

                "review_report": {},

                "final_status": "",

                "human_decision": "",

                "reviewer_comment": ""
            }

            print("\n====================================")
            print("STARTING SUPERVISOR WORKFLOW")
            print("====================================")

            result = supervisor.invoke(
                initial_state,
                config=config
            )

            # =================================================
            # STEP 5: CHECK WHETHER WORKFLOW PAUSED
            # =================================================

            print("\n====================================")
            print("CHECKING HUMAN APPROVAL")
            print("====================================")

            interrupts = result.get(
                "__interrupt__",
                []
            )

            if not interrupts:

                print("\nNo human interruption occurred.")

                print(
                    "Final Status:",
                    result.get("final_status")
                )

                return

            for item in interrupts:

                print("\nHuman Approval Request:")

                print(item.value)

            print("\nWorkflow is PAUSED.")

            # =================================================
            # STEP 6: SIMULATE HUMAN APPROVAL
            # =================================================

            human_decision = {

                "decision": "APPROVED",

                "comment": (
                    "Reviewed the generated answer. "
                    "This is a test approval."
                )
            }

            print("\n====================================")
            print("SUBMITTING HUMAN DECISION")
            print("====================================")

            print(human_decision)

            # =================================================
            # STEP 7: RESUME WORKFLOW
            # =================================================

            final_result = supervisor.invoke(
                Command(
                    resume=human_decision
                ),
                config=config
            )

            # =================================================
            # STEP 8: DISPLAY FINAL RESULT
            # =================================================

            print("\n====================================")
            print("FINAL WORKFLOW RESULT")
            print("====================================")

            print(
                "Final Status:",
                final_result.get("final_status")
            )

            print(
                "Human Decision:",
                final_result.get("human_decision")
            )

            print(
                "Reviewer Comment:",
                final_result.get("reviewer_comment")
            )

            print("\nHuman approval test completed.")


# =====================================================
# STEP 9: EXECUTE TEST
# =====================================================

if __name__ == "__main__":

    test_human_approval()