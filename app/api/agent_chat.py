import logging

from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    Request,
)

from sqlalchemy.orm import Session

from app.database.session import get_db

from app.models.user import User
from app.models.audit_log import AuditLog

from app.api.auth import get_current_user

from app.services.permission_service import (
    check_document_permission,
)

from app.schemas.agent_chat import (
    AgentChatRequest,
    AgentChatResponse,
)

from app.services.agent_chat_service import (
    chat_with_research_agent,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/agents",
    tags=["Research Agent"],
)


# --------------------------------------------------
# AUDIT LOGGING HELPER
# --------------------------------------------------

def create_research_audit(
    db: Session,
    user_id: int,
    document_id: int,
    action: str,
    status: str,
    details: str,
    ip_address: str | None = None,
):

    audit_record = AuditLog(
        user_id=user_id,
        document_id=document_id,
        action=action,
        status=status,
        details=details,
        ip_address=ip_address,
    )

    db.add(audit_record)


# --------------------------------------------------
# RESEARCH AGENT CHAT API
# --------------------------------------------------

@router.post(
    "/chat",
    response_model=AgentChatResponse,
)
def research_agent_chat(
    request: AgentChatRequest,
    http_request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    client_ip = (
        http_request.client.host
        if http_request.client
        else None
    )

    # STEP 1: Verify document access

    check_document_permission(
        db=db,
        user=current_user,
        document_id=request.document_id,
        required_access="read",
    )

    # STEP 2: Record research execution started

    try:

        create_research_audit(
            db=db,
            user_id=current_user.user_id,
            document_id=request.document_id,
            action="RESEARCH_QUERY_STARTED",
            status="SUCCESS",
            details=(
                f"Research query execution started. "
                f"Thread ID: {request.thread_id}"
            ),
            ip_address=client_ip,
        )

        db.commit()

    except Exception:

        db.rollback()

        logger.exception(
            "Could not save research start audit."
        )

        raise HTTPException(
            status_code=500,
            detail="Could not record research execution.",
        )

    # STEP 3: Execute Supervisor Agent

    try:

        response = chat_with_research_agent(
            question=request.question,
            document_id=request.document_id,
            thread_id=request.thread_id,
            db=db,
            current_user=current_user,
        )

        # STEP 4: Prepare API response

        api_response = AgentChatResponse(
            answer=response["answer"],
            thread_id=response["thread_id"],
            messages_in_state=response["messages_in_state"],
            final_status=response["final_status"],
            human_review_required=response["human_review_required"],
            approval_request=response["approval_request"],
            approval_id=response.get("approval_id"),
        )

        # STEP 5: Record successful execution

        create_research_audit(
            db=db,
            user_id=current_user.user_id,
            document_id=request.document_id,
            action="RESEARCH_QUERY_SUCCESS",
            status="SUCCESS",
            details=(
                f"Research agent execution completed. "
                f"Thread ID: {response['thread_id']}; "
                f"Final status: {response['final_status']}"
            ),
            ip_address=client_ip,
        )

        db.commit()

        return api_response

    except ValueError as error:

        db.rollback()

        try:

            create_research_audit(
                db=db,
                user_id=current_user.user_id,
                document_id=request.document_id,
                action="RESEARCH_QUERY_FAILED",
                status="FAILED",
                details=(
                    f"Research execution failed. "
                    f"Error type: {type(error).__name__}; "
                    f"Thread ID: {request.thread_id}"
                ),
                ip_address=client_ip,
            )

            db.commit()

        except Exception:

            db.rollback()

            logger.exception(
                "Could not save research failure audit."
            )

        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except HTTPException:

        db.rollback()

        raise

    except Exception as error:

        db.rollback()

        try:

            create_research_audit(
                db=db,
                user_id=current_user.user_id,
                document_id=request.document_id,
                action="RESEARCH_QUERY_FAILED",
                status="FAILED",
                details=(
                    f"Research execution failed. "
                    f"Error type: {type(error).__name__}; "
                    f"Thread ID: {request.thread_id}"
                ),
                ip_address=client_ip,
            )

            db.commit()

        except Exception:

            db.rollback()

            logger.exception(
                "Could not save research failure audit."
            )

        logger.exception(
            "Supervisor agent failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Supervisor agent processing failed.",
        ) from error