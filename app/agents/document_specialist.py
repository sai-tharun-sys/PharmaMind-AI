from typing import TypedDict, Any

from sqlalchemy import func

from langgraph.graph import StateGraph, START, END

from app.database.connection import SessionLocal

from app.models.document import Document
from app.models.document_chunk import DocumentChunk


# STEP 1: Define Document Agent state
class DocumentAgentState(TypedDict):
    document_id: int

    document_name: str
    document_type: str
    research_project: str
    processing_status: str
    created_at: Any
    file_size: int
    total_chunks: int

    error: str


# STEP 2: Create Document Specialist node
def retrieve_document_details(state: DocumentAgentState):

    print("\nDocument Specialist started.")

    document_id = state["document_id"]

    print("Requested Document ID:", document_id)

    db = SessionLocal()

    try:

        # STEP 3: Retrieve document from PostgreSQL
        document = (
            db.query(Document)
            .filter(Document.document_id == document_id)
            .first()
        )

        # STEP 4: Check whether document exists
        if document is None:

            return {
                "error": f"Document {document_id} was not found.",
                "document_name": "",
                "document_type": "",
                "research_project": "",
                "processing_status": "",
                "created_at": None,
                "file_size": 0,
                "total_chunks": 0
            }

        # STEP 5: Count document chunks
        total_chunks = (
            db.query(func.count(DocumentChunk.chunk_id))
            .filter(
                DocumentChunk.document_id == document_id
            )
            .scalar()
        )

        # STEP 6: Prepare document information
        document_details = {
            "document_name": document.document_name,
            "document_type": document.document_type,
            "research_project": document.research_project or "",
            "processing_status": document.processing_status,
            "created_at": document.created_at,
            "file_size": document.file_size or 0,
            "total_chunks": total_chunks or 0,
            "error": ""
        }

        print("\nDocument information retrieved successfully.")

        return document_details

    except Exception as error:

        print("\nDocument Specialist error:", error)

        return {
            "document_name": "",
            "document_type": "",
            "research_project": "",
            "processing_status": "",
            "created_at": None,
            "file_size": 0,
            "total_chunks": 0,
            "error": str(error)
        }

    finally:

        # STEP 7: Close database connection
        db.close()


# STEP 8: Create LangGraph workflow
workflow = StateGraph(DocumentAgentState)


# STEP 9: Register node
workflow.add_node(
    "retrieve_document_details",
    retrieve_document_details
)


# STEP 10: Define workflow connections
workflow.add_edge(
    START,
    "retrieve_document_details"
)

workflow.add_edge(
    "retrieve_document_details",
    END
)


# STEP 11: Compile workflow
document_specialist_graph = workflow.compile()