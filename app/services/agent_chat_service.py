import os
from pathlib import Path

from dotenv import load_dotenv
from langgraph.types import Command

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

# =====================================================
# STEP 1: PROJECT CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")

os.environ.setdefault(
    "LANGGRAPH_STRICT_MSGPACK",
    "true",
)

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.store.postgres import PostgresStore

from app.core.config import DATABASE_URL

from app.agents.supervisor_agent import (
    build_supervisor_agent,
)

from app.models.approval_request import ApprovalRequest
from app.models.user import User


# =====================================================
# STEP 2: DATABASE CONFIGURATION
# =====================================================

POSTGRES_DSN = DATABASE_URL.set(
    drivername="postgresql"
).render_as_string(
    hide_password=False
)

DEMO_USER_ID = "researcher-demo-001"


# =====================================================
# STEP 3: CHECKPOINT CONFIGURATION
# =====================================================

CHECKPOINT_DIR = (
    BASE_DIR / ".data" / "checkpoints"
)

CHECKPOINT_DB = (
    CHECKPOINT_DIR / "research_assistant.sqlite"
)


# =====================================================
# STEP 4: EXTRACT READABLE TEXT
# =====================================================

def extract_readable_text(content) -> str:

    if isinstance(content, str):

        return content.strip()

    if isinstance(content, list):

        text_parts = []

        for block in content:

            if isinstance(block, dict):

                if block.get("type") in (
                    "text",
                    "output_text",
                ):

                    text = block.get("text")

                    if isinstance(text, str):

                        text_parts.append(text)

            elif hasattr(block, "text"):

                text = block.text

                if isinstance(text, str):

                    text_parts.append(text)

        return "\n".join(text_parts).strip()

    return str(content)


# =====================================================
# STEP 5: CREATE OR RETRIEVE APPROVAL REQUEST
# =====================================================

def get_or_create_approval_request(
    db: Session,
    current_user: User,
    document_id: int,
    thread_id: str,
):

    # -------------------------------------------------
    # CHECK WHETHER APPROVAL ALREADY EXISTS
    # -------------------------------------------------

    existing_approval = (
        db.query(ApprovalRequest)
        .filter(
            ApprovalRequest.thread_id == thread_id
        )
        .first()
    )

    if existing_approval:

        # Verify that the thread belongs to this user
        # and document.

        if (
            existing_approval.requested_by
            != current_user.user_id
            or existing_approval.document_id
            != document_id
        ):

            raise ValueError(
                "This thread is already associated "
                "with another user or document."
            )

        if existing_approval.status != "PENDING":

            raise ValueError(
                "An approval record already exists "
                "for this completed request."
            )

        return existing_approval

    # -------------------------------------------------
    # CREATE NEW APPROVAL REQUEST
    # -------------------------------------------------

    approval = ApprovalRequest(

        thread_id=thread_id,

        requested_by=current_user.user_id,

        document_id=document_id,

        action="REVIEW_RESEARCH_ANSWER",

        status="PENDING",

    )

    try:

        db.add(approval)

        db.commit()

        db.refresh(approval)

    except IntegrityError:

        # Another request may have created the same
        # thread approval concurrently.

        db.rollback()

        existing_approval = (
            db.query(ApprovalRequest)
            .filter(
                ApprovalRequest.thread_id == thread_id
            )
            .first()
        )

        if existing_approval is None:

            raise

        if (
            existing_approval.requested_by
            != current_user.user_id
            or existing_approval.document_id
            != document_id
        ):

            raise ValueError(
                "This thread is already associated "
                "with another user or document."
            )

        if existing_approval.status != "PENDING":

            raise ValueError(
                "An approval record already exists "
                "for this completed request."
            )

        return existing_approval

    return approval


# =====================================================
# STEP 6: CHAT WITH SUPERVISOR AGENT
# =====================================================

def chat_with_research_agent(
    question: str,
    document_id: int,
    thread_id: str,
    db: Session,
    current_user: User,
):

    CHECKPOINT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\n========== SUPERVISOR CHAT STARTED ==========")

    print("Question:", question)

    print("Document ID:", document_id)

    print("Thread ID:", thread_id)

    # =================================================
    # STEP 7: OPEN SQLITE CHECKPOINTER
    # =================================================

    with SqliteSaver.from_conn_string(
        str(CHECKPOINT_DB)
    ) as checkpointer:

        # =================================================
        # STEP 8: OPEN POSTGRESQL MEMORY STORE
        # =================================================

        with PostgresStore.from_conn_string(
            POSTGRES_DSN
        ) as memory_store:

            memory_store.setup()

            print("\nPostgreSQL memory store initialized.")

            # =================================================
            # STEP 9: BUILD SUPERVISOR AGENT
            # =================================================

            supervisor = build_supervisor_agent(
                document_id=document_id,
                checkpointer=checkpointer,
                store=memory_store,
                user_id=DEMO_USER_ID,
            )

            # =================================================
            # STEP 10: CONFIGURE THREAD
            # =================================================

            config = {
                "configurable": {
                    "thread_id": thread_id,
                }
            }

            # =================================================
            # STEP 11: INITIAL STATE
            # =================================================

            initial_state = {

                "question": question,

                "document_id": document_id,

                "thread_id": thread_id,

                "answer": "",

                "context": "",

                "retrieved_chunk_ids": [],

                "review_report": {},

                "final_status": "",

                "human_decision": "",

                "reviewer_comment": "",

            }

            # =================================================
            # STEP 12: EXECUTE SUPERVISOR
            # =================================================

            result = supervisor.invoke(
                initial_state,
                config=config,
            )

            print("\nSupervisor execution completed.")

            # =================================================
            # STEP 13: CHECK HUMAN INTERRUPTION
            # =================================================

            interrupts = result.get(
                "__interrupt__",
                [],
            )

            snapshot = supervisor.get_state(config)

            saved_state = snapshot.values

            answer = extract_readable_text(
                saved_state.get("answer", "")
            )

            if interrupts:

                print("\nHuman approval is required.")

                approval_request = interrupts[0].value

                final_status = "PENDING_HUMAN_REVIEW"

                human_review_required = True

                # -----------------------------------------
                # SAVE APPROVAL REQUEST IN POSTGRESQL
                # -----------------------------------------

                approval_record = get_or_create_approval_request(
                    db=db,
                    current_user=current_user,
                    document_id=document_id,
                    thread_id=thread_id,
                )

                approval_id = approval_record.approval_id

                print(
                    "PostgreSQL Approval ID:",
                    approval_id,
                )

            else:

                approval_request = None

                approval_id = None

                final_status = saved_state.get(
                    "final_status",
                    "UNKNOWN",
                )

                human_review_required = False

            # =================================================
            # STEP 14: GET RESEARCH MESSAGE COUNT
            # =================================================

            research_config = {
                "configurable": {
                    "thread_id": f"{thread_id}:research",
                }
            }

            research_checkpoint = checkpointer.get_tuple(
                research_config
            )

            message_count = 0

            if research_checkpoint:

                channel_values = (
                    research_checkpoint.checkpoint.get(
                        "channel_values",
                        {},
                    )
                )

                messages = channel_values.get(
                    "messages",
                    [],
                )

                message_count = len(messages)

            # =================================================
            # STEP 15: BUILD RESPONSE
            # =================================================

            response = {

                "answer": answer,

                "thread_id": thread_id,

                "messages_in_state": message_count,

                "final_status": final_status,

                "human_review_required": human_review_required,

                "approval_id": approval_id,

                "approval_request": approval_request,

            }

            print("\n========== SUPERVISOR RESULT ==========")

            print("Final Status:", final_status)

            print(
                "Human Review Required:",
                human_review_required,
            )

            print("Approval ID:", approval_id)

            print("\nSupervisor chat completed.")

            return response


# =====================================================
# STEP 16: RESUME HUMAN APPROVAL WORKFLOW
# =====================================================

def resume_supervisor_approval(
    thread_id: str,
    decision: str,
    comment: str = "",
):

    decision = decision.strip().upper()

    if decision not in ("APPROVED", "REJECTED"):

        raise ValueError(
            "Decision must be APPROVED or REJECTED."
        )

    CHECKPOINT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with SqliteSaver.from_conn_string(
        str(CHECKPOINT_DB)
    ) as checkpointer:

        with PostgresStore.from_conn_string(
            POSTGRES_DSN
        ) as memory_store:

            memory_store.setup()

            config = {
                "configurable": {
                    "thread_id": thread_id,
                }
            }

            # -----------------------------------------
            # RETRIEVE SAVED CHECKPOINT
            # -----------------------------------------

            checkpoint = checkpointer.get_tuple(config)

            if checkpoint is None:

                raise ValueError(
                    "No saved workflow exists for this thread."
                )

            saved_values = checkpoint.checkpoint.get(
                "channel_values",
                {},
            )

            document_id = saved_values.get("document_id")

            if document_id is None:

                raise ValueError(
                    "Document ID was not found."
                )

            # -----------------------------------------
            # REBUILD SUPERVISOR
            # -----------------------------------------

            supervisor = build_supervisor_agent(
                document_id=document_id,
                checkpointer=checkpointer,
                store=memory_store,
                user_id=DEMO_USER_ID,
            )

            snapshot = supervisor.get_state(config)

            # -----------------------------------------
            # CHECK WHETHER WORKFLOW IS ALREADY DONE
            # -----------------------------------------

            current_status = snapshot.values.get(
                "final_status"
            )

            if not snapshot.next:

                # Return existing result for an identical
                # repeated submission.

                if current_status == decision:

                    return {

                        "thread_id": thread_id,

                        "final_status": current_status,

                        "reviewer_comment": snapshot.values.get(
                            "reviewer_comment",
                            "",
                        ),

                        "message": (
                            "This decision was already processed."
                        ),

                    }

                raise ValueError(
                    "This workflow has already been completed "
                    "with a different decision."
                )

            # -----------------------------------------
            # VERIFY HUMAN INTERRUPTION
            # -----------------------------------------

            has_pending_interrupt = any(
                task.interrupts
                for task in snapshot.tasks
            )

            if not has_pending_interrupt:

                raise ValueError(
                    "Workflow is not waiting for human approval."
                )

            # -----------------------------------------
            # RESUME WORKFLOW
            # -----------------------------------------

            human_response = {

                "decision": decision,

                "comment": comment,

            }

            supervisor.invoke(
                Command(resume=human_response),
                config=config,
            )

            # -----------------------------------------
            # GET FINAL STATE
            # -----------------------------------------

            final_snapshot = supervisor.get_state(config)

            final_state = final_snapshot.values

            final_status = final_state.get(
                "final_status",
                "UNKNOWN",
            )

            return {

                "thread_id": thread_id,

                "final_status": final_status,

                "reviewer_comment": final_state.get(
                    "reviewer_comment",
                    "",
                ),

                "message": (
                    "Human decision submitted and workflow resumed."
                ),

            }