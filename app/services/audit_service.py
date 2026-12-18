from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def create_audit_log(
    db: Session,
    user_id: int | None,
    document_id: int | None,
    action: str,
    status: str,
    details: str | None = None,
    ip_address: str | None = None,
) -> AuditLog:
    """
    Create an audit record.

    The caller is responsible for committing or rolling back
    the database transaction.
    """

    audit_record = AuditLog(
        user_id=user_id,
        document_id=document_id,
        action=action,
        status=status,
        details=details,
        ip_address=ip_address,
    )

    db.add(audit_record)

    return audit_record