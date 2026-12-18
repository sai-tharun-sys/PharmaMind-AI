import logging
from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    Request,
)
from app.services.permission_service import check_document_permission
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.models.approval_request import ApprovalRequest
from app.services.audit_service import create_audit_log
from app.models.user import User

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

    # -------------------------------------------------
    # STEP 1: FIND APPROVAL REQUEST
    # -------------------------------------------------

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

    # -------------------------------------------------
# STEP 2: VERIFY APPROVAL STATUS
# -------------------------------------------------

# Prevent the requester from reviewing their own request.
    if approval.requested_by == current_user.user_id:

     raise HTTPException(
        status_code=403,
        detail="You cannot review your own approval request.",
    )


# Verify that the manager can access the document.
    if approval.document_id is None:
      raise HTTPException(
        status_code=400,
        detail="This approval request has no associated document.",
    )

    check_document_permission(
    db=db,
    user=current_user,
    document_id=approval.document_id,
    required_access="read",
)

# Verify that this request belongs to a LangGraph workflow.
    if not approval.thread_id:

     raise HTTPException(
        status_code=400,
        detail="This request is not linked to a LangGraph workflow.",
    )


    # -------------------------------------------------
    # IDEMPOTENCY CHECK
    # -------------------------------------------------

    # Case 1: The same decision was already completed.
    if approval.status in ("APPROVED", "REJECTED"):

      if approval.status == decision:

            return AgentApprovalResponse(
                thread_id=thread_id,
                final_status=approval.status,
                reviewer_comment=approval.review_comments or "",
                message="This decision was already processed.",
            )

        # Case 2: A different decision was submitted.
    raise HTTPException(
            status_code=409,
            detail=(
                "This approval request was already completed "
                "with a different decision."
            ),
        )

    # Case 3: Only pending requests can proceed.
    if approval.status != "PENDING":

        raise HTTPException(
            status_code=409,
            detail="Approval request is not in a reviewable state.",
        )

    # -------------------------------------------------
    # STEP 4: VERIFY WORKFLOW RESULT
    # -------------------------------------------------

    final_status = response["final_status"]

    if final_status != decision:

        db.rollback()

        logger.error(
            "Approval decision mismatch for thread %s",
            thread_id,
        )

        raise HTTPException(
            status_code=500,
            detail="The workflow result did not match the submitted decision.",
        )

    # -------------------------------------------------
    # STEP 5: UPDATE POSTGRESQL APPROVAL RECORD
    # -------------------------------------------------

    approval.status = decision

    approval.reviewed_by = current_user.user_id

    approval.reviewed_at = datetime.now(timezone.utc)

    approval.review_comments = request.comment

        # -------------------------------------------------
    # STEP 6: CREATE AUDIT LOG
    # -------------------------------------------------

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
    # -------------------------------------------------
    # STEP 7: RETURN RESPONSE
    # -------------------------------------------------

    return AgentApprovalResponse(

        thread_id=response["thread_id"],

        final_status=final_status,

        reviewer_comment=response["reviewer_comment"],

        message="Approval decision recorded successfully.",

    )
