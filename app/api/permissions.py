from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.session import get_db

from app.models.document import Document
from app.models.user import User
from app.models.document_permission import DocumentPermission

from app.schemas.document_permission import (
    DocumentPermissionCreate,
    DocumentPermissionResponse
)

from app.api.auth import get_current_user


router = APIRouter(
    prefix="/documents",
    tags=["Document Permissions"]
)


@router.post(
    "/{document_id}/permissions",
    response_model=DocumentPermissionResponse,
    status_code=status.HTTP_201_CREATED
)
def grant_document_permission(
    document_id: int,
    request: DocumentPermissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # STEP 1: Only managers can grant permissions
    if current_user.role != "manager":

        raise HTTPException(
            status_code=403,
            detail="Only managers can grant document permissions."
        )

    # STEP 2: Check whether document exists
    document = (
        db.query(Document)
        .filter(Document.document_id == document_id)
        .first()
    )

    if document is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    # STEP 3: Check whether target user exists
    user = (
        db.query(User)
        .filter(User.user_id == request.user_id)
        .first()
    )

    if user is None:

        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    # STEP 4: Check for existing permission
    existing_permission = (
        db.query(DocumentPermission)
        .filter(
            DocumentPermission.document_id == document_id,
            DocumentPermission.user_id == request.user_id
        )
        .first()
    )

    if existing_permission is not None:

        raise HTTPException(
            status_code=409,
            detail="Permission already exists for this user and document."
        )

    # STEP 5: Create permission record
    permission = DocumentPermission(
        document_id=document_id,
        user_id=request.user_id,
        access_level=request.access_level
    )

    try:

        db.add(permission)
        db.commit()
        db.refresh(permission)

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Permission already exists."
        )

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not grant document permission."
        )

    # STEP 6: Return permission details
    return permission