from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.audit_log import AuditLog
from app.models.user import User

from app.schemas.audit import AuditLogResponse

from app.api.auth import require_roles


router = APIRouter(
    prefix="/audit",
    tags=["Audit Logs"]
)


@router.get(
    "/logs",
    response_model=list[AuditLogResponse]
)
def get_audit_logs(
    user_id: int | None = None,
    document_id: int | None = None,
    action: str | None = None,

    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_roles("manager")
    )
):

    query = db.query(AuditLog)

    # Filter by user
    if user_id is not None:
        query = query.filter(
            AuditLog.user_id == user_id
        )

    # Filter by document
    if document_id is not None:
        query = query.filter(
            AuditLog.document_id == document_id
        )

    # Filter by action
    if action is not None:
        query = query.filter(
            AuditLog.action == action
        )

    # Newest records first
    audit_logs = (
        query
        .order_by(AuditLog.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return audit_logs