from app.database.connection import SessionLocal

from app.models.user import User
from app.models.audit_log import AuditLog

from app.services.audit_service import create_audit_log
from app.models.user import User
from app.models.document import Document

db = SessionLocal()

try:
    record = create_audit_log(
        db=db,
        user_id=2,
        document_id=1,
        action="AUDIT_TEST",
        status="SUCCESS",
        details="Testing the audit logging service.",
        ip_address="127.0.0.1"
    )

    print("Audit log created successfully!")
    print("Audit ID:", record.audit_id)

finally:
    db.close()