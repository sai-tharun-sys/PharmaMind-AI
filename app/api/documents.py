import uuid

from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    BackgroundTasks,
    HTTPException,
    status
)

from pydantic import BaseModel, Field

from sqlalchemy.orm import Session

from app.database.session import get_db

from app.models.document import Document
from app.models.user import User

from app.api.auth import get_current_user

from app.services.document_processor import process_document

from app.services.permission_service import check_document_permission
from app.services.audit_service import create_audit_log
from fastapi import Request


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
    )


# --------------------------------------------------
# DOCUMENT UPDATE REQUEST SCHEMA
# --------------------------------------------------

class DocumentUpdate(BaseModel):

    document_name: str = Field(
        min_length=1,
        max_length=255
    )


# --------------------------------------------------
# DOCUMENT UPLOAD API WITH AUTHENTICATION AND AUDIT
# --------------------------------------------------

@router.post("/upload")
async def upload_document(
    request: Request,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    allowed_extensions = {
        ".pdf",
        ".docx",
        ".csv"
    }

    original_filename = Path(file.filename or "").name

    extension = Path(original_filename).suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX, and CSV files are supported"
        )

    max_file_size = 20 * 1024 * 1024

    upload_directory = Path(".data/uploads")

    upload_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    unique_filename = f"{uuid.uuid4()}{extension}"

    file_path = upload_directory / unique_filename

    file_size = 0

    try:

        with file_path.open("wb") as uploaded_file:

            while True:

                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                file_size += len(chunk)

                if file_size > max_file_size:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds the 20 MB limit"
                    )

                uploaded_file.write(chunk)

        if file_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        new_document = Document(
            document_name=original_filename,
            document_type=extension.replace(".", "").upper(),
            processing_status="pending",
            storage_path=str(file_path.resolve()),
            file_size=file_size
        )

        db.add(new_document)

        db.flush()

        client_ip = (
            request.client.host
            if request.client
            else None
        )

        create_audit_log(
            db=db,
            user_id=current_user.user_id,
            document_id=new_document.document_id,
            action="DOCUMENT_UPLOAD",
            status="SUCCESS",
            details=(
                f"Uploaded document: {original_filename}; "
                f"File size: {file_size} bytes"
            ),
            ip_address=client_ip
        )

        db.commit()

        db.refresh(new_document)

        background_tasks.add_task(
            process_document,
            new_document.document_id
        )

        return {
            "message": "Document uploaded successfully",
            "document_id": new_document.document_id,
            "document_name": new_document.document_name,
            "processing_status": new_document.processing_status,
            "uploaded_by": current_user.username
        }

    except Exception:

        db.rollback()

        file_path.unlink(missing_ok=True)

        raise

    finally:

        await file.close()

# --------------------------------------------------
# SECURE DOCUMENT READ API
# --------------------------------------------------

@router.get("/{document_id}/secure")
def get_secure_document(
    document_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Step 1: Find the requested document
    document = (
        db.query(Document)
        .filter(Document.document_id == document_id)
        .first()
    )

    # Step 2: Check whether the document exists
    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    # Step 3: Check document-level permissions
    try:

        check_document_permission(
            db=db,
            user=current_user,
            document_id=document_id,
            required_access="read"
        )

    except HTTPException as error:

        # Record denied document access
        create_audit_log(
            db=db,
            user_id=current_user.user_id,
            document_id=document_id,
            action="DOCUMENT_ACCESS",
            status="DENIED",
            details=error.detail,
            ip_address=request.client.host if request.client else None
        )

        raise

    # Step 4: Record successful document access
    create_audit_log(
        db=db,
        user_id=current_user.user_id,
        document_id=document_id,
        action="DOCUMENT_ACCESS",
        status="SUCCESS",
        details="User successfully accessed the document.",
        ip_address=request.client.host if request.client else None
    )

    # Step 5: Return document information
    return {
        "message": "Document access granted.",
        "document_id": document.document_id,
        "document_name": document.document_name,
        "processing_status": document.processing_status,
        "accessed_by": current_user.username,
        "user_role": current_user.role
    }

# --------------------------------------------------
# SECURE DOCUMENT UPDATE API
# --------------------------------------------------

@router.put("/{document_id}")
def update_document(
    document_id: int,
    request: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Step 1: Find the requested document
    document = (
        db.query(Document)
        .filter(Document.document_id == document_id)
        .first()
    )

    # Step 2: Check whether the document exists
    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found."
        )

    # Step 3: Check write permission
    check_document_permission(
        db=db,
        user=current_user,
        document_id=document_id,
        required_access="write"
    )

    # Step 4: Validate the new document name
    new_document_name = request.document_name.strip()

    if not new_document_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document name cannot be empty."
        )

    # Step 5: Update the document name
    document.document_name = new_document_name

    # Step 6: Save changes in PostgreSQL
    db.commit()

    db.refresh(document)

    # Step 7: Return updated information
    return {
        "message": "Document updated successfully.",
        "document_id": document.document_id,
        "document_name": document.document_name,
        "updated_by": current_user.username
    }