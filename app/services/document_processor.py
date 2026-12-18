from pathlib import Path

from app.database.connection import SessionLocal
from app.models.document import Document
from app.models.audit_log import AuditLog

from app.services.document_extractor import (
    extract_pdf_text,
    extract_docx_text,
    extract_csv_text
)

from app.services.text_cleaner import clean_text
from app.services.document_classifier import classify_document
from app.services.chunker import split_text_into_chunks
from app.services.chunk_storage import save_document_chunks


# --------------------------------------------------
# PROJECT DIRECTORIES
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

EXTRACTED_DIR = BASE_DIR / ".data" / "extracted"


# --------------------------------------------------
# AUDIT LOGGING HELPER
# --------------------------------------------------

def add_processing_audit(
    db,
    document_id: int,
    action: str,
    status: str,
    details: str
):
    audit_record = AuditLog(
        user_id=None,
        document_id=document_id,
        action=action,
        status=status,
        details=details,
        ip_address=None
    )

    db.add(audit_record)


# --------------------------------------------------
# DOCUMENT PROCESSING PIPELINE
# --------------------------------------------------

def process_document(document_id: int):

    db = SessionLocal()

    try:

        # STEP 1: Retrieve document

        document = (
            db.query(Document)
            .filter(Document.document_id == document_id)
            .first()
        )

        if document is None:

            print(f"Document {document_id} not found.")

            return

        # STEP 2: Mark processing as started

        document.processing_status = "processing"

        add_processing_audit(
            db=db,
            document_id=document_id,
            action="DOCUMENT_PROCESSING_STARTED",
            status="SUCCESS",
            details="Document processing started."
        )

        db.commit()

        # STEP 3: Identify file extension

        file_path = Path(document.storage_path)

        file_extension = file_path.suffix.lower()

        # STEP 4: Extract document text

        if file_extension == ".pdf":

            extracted_text = extract_pdf_text(
                document.storage_path
            )

        elif file_extension == ".docx":

            extracted_text = extract_docx_text(
                document.storage_path
            )

        elif file_extension == ".csv":

            extracted_text = extract_csv_text(
                document.storage_path
            )

        else:

            raise ValueError(
                f"Unsupported document format: {file_extension}"
            )

        # STEP 5: Clean extracted text

        cleaned_text = clean_text(extracted_text)

        if not cleaned_text:

            raise ValueError(
                "No readable text was extracted."
            )

        # STEP 6: Classify document

        classification_result = classify_document(
            cleaned_text
        )

        document_category = classification_result[
            "document_category"
        ]

        classification_confidence = classification_result[
            "confidence"
        ]

        classification_status = classification_result[
            "status"
        ]

        matched_keywords = classification_result[
            "matched_keywords"
        ]

        print("\n========== DOCUMENT CLASSIFICATION ==========")

        print("Document Category:", document_category)

        print("Confidence:", classification_confidence)

        print("Classification Status:", classification_status)

        print("Matched Keywords:", matched_keywords)

        # STEP 7: Save document category

        document.document_category = document_category

        # STEP 8: Create extracted-text directory

        EXTRACTED_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        # STEP 9: Save extracted text

        extracted_file_path = (
            EXTRACTED_DIR / f"{document_id}.txt"
        )

        extracted_file_path.write_text(
            cleaned_text,
            encoding="utf-8"
        )

        # STEP 10: Update extracted-text path

        document.extracted_text_path = str(
            extracted_file_path
        )

        # STEP 11: Split text into chunks

        chunks = split_text_into_chunks(
            cleaned_text
        )

        # STEP 12: Save chunks in PostgreSQL

        save_document_chunks(
            db=db,
            document_id=document_id,
            chunks=chunks
        )

        # STEP 13: Mark processing as successful

        document.processing_status = "processed"

        add_processing_audit(
            db=db,
            document_id=document_id,
            action="DOCUMENT_PROCESSING_SUCCESS",
            status="SUCCESS",
            details=(
                f"Document processed successfully. "
                f"Category: {document_category}; "
                f"Total chunks: {len(chunks)}"
            )
        )

        db.commit()

        print("\n========== DOCUMENT PROCESSING RESULT ==========")

        print("Document ID:", document_id)

        print("Document Category:", document_category)

        print("Total Chunks:", len(chunks))

        print(
            f"Document {document_id} processed successfully."
        )

    except Exception as error:

        db.rollback()

        try:

            document = (
                db.query(Document)
                .filter(Document.document_id == document_id)
                .first()
            )

            if document:

                document.processing_status = "failed"

                add_processing_audit(
                    db=db,
                    document_id=document_id,
                    action="DOCUMENT_PROCESSING_FAILED",
                    status="FAILED",
                    details=(
                        "Document processing failed. "
                        f"Error type: {type(error).__name__}"
                    )
                )

                db.commit()

        except Exception:

            db.rollback()

            print(
                "Could not save document processing failure audit."
            )

        print(
            f"Document processing failed: {error}"
        )

    finally:

        db.close()