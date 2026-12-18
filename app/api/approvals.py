import logging
from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Request,
)

from sqlalchemy.orm import Session

from app.database.session import get_db

from app.models.approval_request import ApprovalRequest
from app.models.audit_log import AuditLog
from app.models.document import Document
from app.models.user import User

from app.schemas.approval import (
    ApprovalRequestCreate,
    ApprovalDecision,
)

from app.api.auth import (
    get_current_user,
    require_roles,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/approvals",
    tags=["Approvals"],
)


# =====================================================
# CREATE APPROVAL REQUEST
# =====================================================

@router.post(
    "/request",
    status_code=status.HTTP_201_CREATED,
)
def create_approval_request(
    request: ApprovalRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    document = (
        db.query(Document)
        .filter(
            Document.document_id == request.document_id
        )
        .first()
    )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    approval = ApprovalRequest(

        requested_by=current_user.user_id,

        document_id=request.document_id,

        action=request.action,

        status="PENDING",

    )

    try:

        db.add(approval)

        db.commit()

        db.refresh(approval)

    except Exception as error:

        db.rollback()

        logger.exception(
            "Failed to create approval request."
        )

        raise HTTPException(
            status_code=500,
            detail="Could not create approval request.",
        ) from error

    return {

        "message": "Approval request submitted successfully.",

        "approval_id": approval.approval_id,

        "document_id": approval.document_id,

        "requested_by": approval.requested_by,

        "action": approval.action,

        "status": approval.status,

    }


# =====================================================
# REVIEW ORDINARY APPROVAL REQUEST
# =====================================================

@router.patch("/{approval_id}/review")
def review_approval_request(
    approval_id: int,
    request: ApprovalDecision,
    http_request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("manager")),
):

    # -------------------------------------------------
    # STEP 1: FIND APPROVAL
    # -------------------------------------------------

    approval = (
        db.query(ApprovalRequest)
        .filter(
            ApprovalRequest.approval_id == approval_id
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
    # STEP 2: PREVENT LANGGRAPH BYPASS
    # -------------------------------------------------

    if approval.thread_id is not None:

        raise HTTPException(
            status_code=409,
            detail=(
                "This approval belongs to an Agent workflow. "
                "Use POST /agents/approvals/{thread_id}/decision "
                "to submit the decision."
            ),
        )

    # -------------------------------------------------
    # STEP 3: CHECK PENDING STATUS
    # -------------------------------------------------
    
    # Agent-generated approvals must use the LangGraph endpoint.
    if approval.thread_id is not None:

       raise HTTPException(
        status_code=409,
        detail=(
            "This approval belongs to a LangGraph workflow. "
            "Use POST /agents/approvals/{thread_id}/decision."
        )
    )
    if approval.status != "PENDING":

        raise HTTPException(
            status_code=409,
            detail="This request has already been reviewed.",
        )

    # -------------------------------------------------
    # STEP 4: UPDATE APPROVAL
    # -------------------------------------------------

    decision = request.decision

    approval.status = decision

    approval.reviewed_by = current_user.user_id

    approval.reviewed_at = datetime.now(timezone.utc)

    approval.review_comments = request.review_comments

    # -------------------------------------------------
    # STEP 5: CREATE AUDIT LOG
    # -------------------------------------------------

    client_ip = (
        http_request.client.host
        if http_request.client
        else None
    )

    audit_record = AuditLog(

        user_id=current_user.user_id,

        document_id=approval.document_id,

        action="DOCUMENT_APPROVAL_DECISION",

        status=decision,

        details=(
            f"Approval ID: {approval.approval_id}; "
            f"Manager comment: {request.review_comments}"
        ),

        ip_address=client_ip,

    )

    try:

        db.add(audit_record)

        db.commit()

        db.refresh(approval)

    except Exception as error:

        db.rollback()

        logger.exception(
            "Failed to update approval request."
        )

        raise HTTPException(
            status_code=500,
            detail="Could not update approval request.",
        ) from error

    return {

        "message": "Approval request reviewed successfully.",

        "approval_id": approval.approval_id,

        "status": approval.status,

        "reviewed_by": approval.reviewed_by,

        "reviewed_at": approval.reviewed_at,

        "review_comments": approval.review_comments,

    }


# =====================================================
# GET PENDING APPROVALS
# =====================================================

@router.get("/pending")
def get_pending_approvals(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("manager")),
):

    approvals = (
        db.query(ApprovalRequest)
        .filter(
            ApprovalRequest.status == "PENDING"
        )
        .order_by(
            ApprovalRequest.requested_at.asc()
        )
        .all()
    )

    approval_list = []

    for approval in approvals:

        approval_list.append({

            "approval_id": approval.approval_id,

            "thread_id": approval.thread_id,

            "document_id": approval.document_id,

            "requested_by": approval.requested_by,

            "action": approval.action,

            "status": approval.status,

            "requested_at": approval.requested_at,

        })

    return {

        "total_pending": len(approval_list),

        "approvals": approval_list,

    }


# =====================================================
# GET APPROVAL STATUS
# =====================================================

@router.get("/{approval_id}")
def get_approval_status(
    approval_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    approval = (
        db.query(ApprovalRequest)
        .filter(
            ApprovalRequest.approval_id == approval_id
        )
        .first()
    )

    if approval is None:

        raise HTTPException(
            status_code=404,
            detail="Approval request not found.",
        )

    # Managers can view all requests.
    # Researchers can view only their own requests.

    if (
        current_user.role != "manager"
        and approval.requested_by != current_user.user_id
    ):

        raise HTTPException(
            status_code=403,
            detail="You cannot view this approval request.",
        )

    return {

        "approval_id": approval.approval_id,

        "thread_id": approval.thread_id,

        "document_id": approval.document_id,

        "requested_by": approval.requested_by,

        "action": approval.action,

        "status": approval.status,

        "requested_at": approval.requested_at,

        "reviewed_by": approval.reviewed_by,

        "reviewed_at": approval.reviewed_at,

        "review_comments": approval.review_comments,

    }