import logging
from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    Request,
)

from sqlalchemy.orm import Session

from app.database.session import get_db

from app.models.approval_request import ApprovalRequest
from app.models.user import User

from app.services.permission_service import (
    check_document_permission,
)

from app.services.audit_service import create_audit_log

from app.schemas.agent_approval import (
    AgentApprovalRequest,
    AgentApprovalResponse,
)

from app.api.auth import require_roles

from app.services.agent_chat_service import (
    resume_supervisor_approval,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/agents/approvals",
    tags=["Human Approval"],
)


# =====================================================
# SUBMIT HUMAN APPROVAL DECISION
# =====================================================

@router.post(
    "/{thread_id}/decision",
    response_model=AgentApprovalResponse,
)
def submit_approval_decision(
    thread_id: str,
    request: AgentApprovalRequest,
    http_request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("manager")),
):

    decision = request.decision.strip().upper()

    # STEP 1: Validate decision

    if decision not in ("APPROVED", "REJECTED"):

        raise HTTPException(
            status_code=400,
            detail="Decision must be APPROVED or REJECTED.",
        )

    try:

        # STEP 2: Find approval request

        approval = (
            db.query(ApprovalRequest)
            .filter(
                ApprovalRequest.thread_id == thread_id
            )
            .with_for_update()
            .first()
        )

        if approval is None:

            raise HTTPException(
                status_code=404,
                detail="Approval request not found.",
            )

        # STEP 3: Prevent self-approval

        if approval.requested_by == current_user.user_id:

            raise HTTPException(
                status_code=403,
                detail="You cannot review your own approval request.",
            )

        # STEP 4: Verify document permission

        if approval.document_id is None:

            raise HTTPException(
                status_code=400,
                detail="Approval request has no associated document.",
            )

        check_document_permission(
            db=db,
            user=current_user,
            document_id=approval.document_id,
            required_access="read",
        )

        # STEP 5: Verify workflow association

        if not approval.thread_id:

            raise HTTPException(
                status_code=400,
                detail="Approval request is not linked to a workflow.",
            )

        # STEP 6: Idempotency check

        if approval.status in ("APPROVED", "REJECTED"):

            if approval.status == decision:

                return AgentApprovalResponse(
                    thread_id=thread_id,
                    final_status=approval.status,
                    reviewer_comment=approval.review_comments or "",
                    message="This decision was already processed.",
                )

            raise HTTPException(
                status_code=409,
                detail=(
                    "This approval request was already completed "
                    "with a different decision."
                ),
            )

        if approval.status != "PENDING":

            raise HTTPException(
                status_code=409,
                detail="Approval request is not in a reviewable state.",
            )

        # STEP 7: Resume LangGraph workflow

        response = resume_supervisor_approval(
            thread_id=thread_id,
            decision=decision,
            comment=request.comment or "",
        )

        # STEP 8: Verify workflow result

        final_status = response.get("final_status")

        if final_status != decision:

            raise HTTPException(
                status_code=409,
                detail=(
                    "The workflow result did not match "
                    "the submitted decision."
                ),
            )

        # STEP 9: Update PostgreSQL approval record

        approval.status = decision

        approval.reviewed_by = current_user.user_id

        approval.reviewed_at = datetime.now(timezone.utc)

        approval.review_comments = request.comment

        # STEP 10: Create audit log

        client_ip = (
            http_request.client.host
            if http_request.client
            else None
        )

        create_audit_log(
            db=db,
            user_id=current_user.user_id,
            document_id=approval.document_id,
            action="AGENT_APPROVAL_DECISION",
            status=decision,
            details=(
                f"Approval ID: {approval.approval_id}; "
                f"Thread ID: {thread_id}; "
                f"Manager comment: {request.comment}"
            ),
            ip_address=client_ip,
        )

        # STEP 11: Commit database transaction

        db.commit()

        logger.info(
            "Approval %s completed with status %s",
            approval.approval_id,
            decision,
        )

        # STEP 12: Return response

        return AgentApprovalResponse(
            thread_id=thread_id,
            final_status=final_status,
            reviewer_comment=response.get("reviewer_comment", ""),
            message=response.get(
                "message",
                "Approval decision recorded successfully.",
            ),
        )

    except HTTPException:

        db.rollback()
        raise

    except ValueError as error:

        db.rollback()

        logger.warning(
            "Approval workflow validation failed: %s",
            error,
        )

        raise HTTPException(
            status_code=409,
            detail=str(error),
        )

    except Exception:

        db.rollback()

        logger.exception(
            "Unexpected error while processing approval for thread %s",
            thread_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Could not process the approval decision.",
        )