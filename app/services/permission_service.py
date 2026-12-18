from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.document_permission import DocumentPermission
from app.models.user import User


def check_document_permission(
    db: Session,
    user: User,
    document_id: int,
    required_access: str = "read"
):

    # Step 1: Validate the requested access level
    permission_hierarchy = {
        "read": ["read", "write", "admin"],
        "write": ["write", "admin"],
        "admin": ["admin"]
    }

    if required_access not in permission_hierarchy:
        raise ValueError("Invalid access level.")

    # Step 2: Administrators can access all documents
    if user.role == "admin":
        return True

    # Step 3: Find the user's document permission
    permission = (
        db.query(DocumentPermission)
        .filter(
            DocumentPermission.user_id == user.user_id,
            DocumentPermission.document_id == document_id
        )
        .first()
    )

    # Step 4: Reject users without permission
    if permission is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this document."
        )

    # Step 5: Check whether permission is sufficient
    allowed_levels = permission_hierarchy[required_access]

    if permission.access_level not in allowed_levels:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient document permissions."
        )

    return True